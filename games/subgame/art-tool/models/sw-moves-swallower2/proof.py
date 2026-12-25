from asset import *
import ctypes as ct,io
from PIL import Image,ImageDraw,ImageFont
tex=np.array(Image.open(io.BytesIO(view(6,base,data))).convert('RGB'))
draw=ct.CDLL('./tmp/flat.dylib').draw
draw.restype=None
def render(xyz,w=500,h=500,angle=0,elev=0,black=False,scale=None,focus=None,hero=False,ss=2):
    if hero:
        eye=v(0,-7.35,2.38)
        direction=unit(v(0,0,2.6)-eye)
        q=np.einsum('nj,ij->ni',xyz-eye,np.array([X,np.cross(direction,X),direction]))
        q[:,:2]*=5.3/np.maximum(q[:,2:],.2)
    else:
        q=np.einsum('nj,ji->ni',xyz,yaw(angle)@pitch(elev)@np.array([X,-Z,Y]).T)
        q[:,2]+=1000
    if focus is None:focus=(q[:,:2].min(0)+q[:,:2].max(0))/2
    if scale is None:scale=.92*min(np.array([w,h])/np.ptp(q[:,:2],axis=0))
    q[:,:2]=(q[:,:2]-focus)*scale*ss+np.array([w,h])*ss/2
    q=np.ascontiguousarray(q,dtype='d')
    assert np.isfinite(q).all()
    out=np.zeros((h*ss,w*ss,4),'B')
    ptr=lambda a:ct.c_void_p(a.ctypes.data)
    draw(ptr(out),w*ss,h*ss,ptr(q),ptr(F),len(F),ptr(UV),ptr(tex),int(black))
    return Image.fromarray(out).resize((w,h),Image.Resampling.LANCZOS)
def paste(im,pic,x,y):im.paste(pic,(int(x),int(y)),pic)
def turn(points,fn):
    im=Image.new('RGB',(1600,520),'#d1dcd9')
    for i,a in enumerate([0,90,180,-36]):paste(im,render(points,400,510,a,ss=3),i*400,5)
    im.save('tmp/'+fn+'.png')
if __name__=='__main__':
    turn(skin(P,W,afloat(0)),'original')
