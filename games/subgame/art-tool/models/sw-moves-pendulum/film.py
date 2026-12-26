from scene import *
from PIL import Image,ImageDraw,ImageFont
import ctypes,io
lib=ctypes.CDLL('tmp/draw.dylib')
def ptr(a):return ctypes.c_void_p(a.ctypes.data)
def font(size):return ImageFont.truetype('Helvetica.ttc',size)
def cam(angle,h):
    A=yaw(angle)@pitch(-h)
    return np.array([-A@X,-A@Z,A@Y])
def render(a,ps,cam,w,h,scale,center,ss=2,bg=(48,56,66)):
    if not hasattr(a,'img'):a.img=np.ascontiguousarray(Image.open(io.BytesIO(a.jpg)).convert('RGB'))
    w=w*ss;h=h*ss
    out=np.empty((h,w,3),'u1');out[:]=bg
    depth=np.full((h,w),-100.,'f')
    for m,p in zip(a.mesh,ps):
        pp=np.ascontiguousarray((p-center)@cam.T*[ss*scale,ss*scale,1]+[w/2,h/2,0],dtype='d')
        lib.draw(ptr(out),ptr(depth),w,h,len(m['F']),ptr(pp),ptr(m['F']),ptr(m['TEXCOORD_0']),ptr(a.img),len(a.img))
    return Image.fromarray(out).resize((w//ss,h//ss),Image.Resampling.LANCZOS)
def sequence(a,n,num=12):
    return [[a.points(f,i) for i in range(2)] for f in [a.pose(n,t) for t in np.linspace(0,a.clips[n][0][-1],num)]]
def strip(a,ps,camera,w,h,bg=(48,56,66),ss=2,fit=True):
    frames=[]
    for pair in ps:
        q=np.vstack(pair)@camera.T
        frames.append([q.min(0),q.max(0)])
    box=np.asarray(frames)
    if fit:
        ymin=np.min(box[:,0,1]);ymax=np.max(box[:,1,1])
        scale=min(.945*w/np.max(box[:,1,0]-box[:,0,0]),.94*h/(ymax-ymin))
    im=Image.new('RGB',(w*len(ps),h),bg)
    for j,p in enumerate(ps):
        lo,hi=box[j]
        ctr=(lo+hi)*.5
        if fit:ctr[1]=.5*(ymin+ymax)
        else:scale=min(.94*w/(hi[0]-lo[0]),.94*h/(hi[1]-lo[1]))
        im.paste(render(a,p,camera,w,h,scale,camera.T@ctr,ss,bg),(j*w,0))
    return im
def ref(file,clips):
    a=Asset('refs/'+file+'.glb')
    im=Image.new('RGB',(10*164,len(clips)*177),(38,46,56))
    for i,n in enumerate(clips):
        r=strip(a,sequence(a,n,10),cam(-63,10),164,159)
        im.paste(r,(0,i*177+18))
        ImageDraw.Draw(im).text((10,i*177),n,font=font(15))
    im.save('tmp/'+file+'-ref.jpg',quality=94)
if __name__=='__main__':
    ref('sw-body',['ready','run','roll','light','heavy','hurt'])
    ref('sw-moves-maul',['maul-light1','maul-light2','maul-heavy','maul-run-hit','maul-roll-hit','maul-fall-hit'])
