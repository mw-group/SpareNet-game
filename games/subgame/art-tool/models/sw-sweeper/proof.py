from shape import *
from PIL import Image,ImageDraw,ImageFont
import os,ctypes,subprocess
if not os.path.isfile('tmp/raster.dylib') or os.path.getmtime('tmp/raster.dylib')<os.path.getmtime('raster.c'):
    subprocess.run(['clang','-O3','-shared','-fPIC','raster.c','-o','tmp/raster.dylib'],check=True,env=dict(os.environ,TMPDIR=os.path.abspath('tmp')))
draw=ctypes.CDLL(os.path.abspath('tmp/raster.dylib')).draw
draw.argtypes=[ctypes.c_int]*3+[ctypes.c_void_p]*6
draw.restype=None
def setup(objects,pixels):
    global meshes,atlas
    meshes=objects
    atlas=np.ascontiguousarray(pixels,np.uint8)
def view(az,el=0,act='',t=0,ppm=220,ss=3,distance=0):
    d=pose(act,t)
    shapes=[m.skin(d) for m in meshes]
    camera=yaw(az)@turn(-el)
    projected=[]
    for p in shapes:
        a,b,c=((p-Z*1.3)@camera).T
        w=1/(1+b/distance) if distance else np.ones_like(b)
        projected.append(np.stack([a*w,-c*w,w if distance else -b,w],axis=1))
    pts=np.vstack(projected)
    left,top=pts.min(0)[:2]
    width,height=np.ceil((pts.max(0)[:2]-[left,top])*ppm+3).astype(int)
    canvas=np.zeros((height*ss,width*ss),np.uint8)
    depth=np.full(canvas.shape,-50,np.float32)
    for m,p in zip(meshes,projected):
        p[:,:2]=((p[:,:2]-[left,top])*ppm+1.5)*ss-.5
        arrays=[np.ascontiguousarray(p,np.float64),np.ascontiguousarray(m.U,np.float64),np.ascontiguousarray(m.T,np.int32),atlas,depth,canvas]
        draw(width*ss,height*ss,len(m.T),*[a.ctypes.data for a in arrays])
    out=Image.fromarray(canvas).convert('RGBA')
    out.putalpha(Image.fromarray((depth>-50).astype(np.uint8)*255))
    return out.resize((width,height),Image.Resampling.LANCZOS)
def center(sheet,im,x,y):
    sheet.paste(im,(round(x-im.width/2),round(y-im.height/2)),im)
def gallery():
    sheet=Image.new('RGB',(1920,1440),(146,)*3)
    for i,az in enumerate([0,45,90,135,180,215,270,320]):
        im=view(az,4 if i<6 else 13,ppm=244)
        center(sheet,im,240+480*(i%4),360+720*(i//4))
    sheet.save('tmp/turn.png')
    sheet=Image.new('RGB',(1800,1200),(160,)*3)
    for i,(n,t) in enumerate([('draw',0),('lean',0),('bow',0),('seat',0),('lift',115),('push',0),('sweeps',0),('sweeps',5),('sweeps',12),('sweeps',19),('sweeps',24),('sweeps',38)]):
        az=78 if i<10 else 138
        im=view(az,4,n,t,135 if i!=5 else 100)
        center(sheet,im,225+450*(i%4),200+400*(i//4))
    sheet.save('tmp/poses.png')
if __name__=='__main__':
    setup(build(),Image.open('tmp/ink.jpg').convert('L'));gallery()
