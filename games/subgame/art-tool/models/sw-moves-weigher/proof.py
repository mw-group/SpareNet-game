"""Contact prints of the actual UVs at the game distance. Run with python3."""
from stage import *
from render import ras
from PIL import Image,ImageDraw,ImageFont
img=src.texture()
def project(P,az=0,el=3,eye=None):
    if eye is None:return P@(pitch(-el)@yaw(az)).T
    # Looking over a 1.80 m traveller, 2.50 m from the mark
    E=np.array(eye)
    direction=unit(E-v(0,0,1.24))
    right=unit(cross(direction,Z));up=cross(right,direction)
    q=(P-E)@np.stack([right,direction,up]).T
    q[:,[0,2]]*=-norm(E-v(0,0,1.24))/q[:,1:2]
    return q
def picture(P,w,h,bg=231,sil=False,ss=2,pad=6,scale=None,center=None):
    low=P.min(0);high=P.max(0)
    s=min((w-2*pad)/(high[0]-low[0]),(h-2*pad)/(high[2]-low[2]))
    if scale is not None:s=min(s,scale)
    if center is None:center=(low+high)/2
    return ras(P,src.f,src.uv,img*0 if sil else img,0,0,w,h,s,bg,center,ss)
def printgrid(frames,file,w=320,h=300,angles=(0,90,'game'),sil=False,load=None,ss=2):
    paper=Image.new('L',(w*len(frames),h*len(angles)),228)
    for i,(n,t) in enumerate(frames):
        p=load.sample(n,t) if load else skin(pose(n,t))
        for j,a in enumerate(angles):
            eye=(-.38,6,2.54) if a=='game' else None
            q=project(p,0 if eye else a,3,eye)
            im=picture(q,w,h,230-9*(i%2),sil,ss,10)
            ImageDraw.Draw(im).text((7,5),n+' '+str(round(t,2)),fill=62,font=ImageFont.truetype('Helvetica.ttc',13))
            paper.paste(im,(i*w,j*h))
    paper.save('tmp/'+file+'.png')
warn=[('notice',0),('dip',21),('tail',21),('round',21),('kick',14)]
if __name__=='__main__':
    if sys.argv[1]=='grid':
        printgrid([(n,float(t)) for n,t in (s.split('/') for s in sys.argv[2:])],'grid')
    if sys.argv[1]=='sil':printgrid(warn,'sil',336,325,sil=True)

def review(label,names,load=None,sz=172):
    # Twelve equally spaced instants. Each block reads front / profile / over shoulder.
    for j in range(0,len(names),3):
        seq=names[j:j+3];w=sz;h=int(w*.92)
        out=Image.new('L',(w*12,(h*3+22)*len(seq)),224)
        draw=ImageDraw.Draw(out);font=ImageFont.truetype('Helvetica.ttc',15)
        for row,n in enumerate(seq):
            top=row*(h*3+22)
            draw.rectangle((0,top,out.width,top+21),fill=24)
            draw.text((9,top+1),n.upper()+'    /    FRONT     PROFILE     HERO',fill=239,font=font)
            for i,t in enumerate(np.linspace(0,lengths[n],12)):
                p=load.sample(n,t) if load else skin(pose(n,t))
                for k,ax in enumerate([0,90,None]):
                    q=project(p,ax if k<2 else 0,1.5,(-.39,5.32,2.6) if k==2 else None)
                    im=picture(q,w,h,233-6*(i%2)-9*(k==1),False,1,pad=5)
                    out.paste(im,(i*w,top+22+k*h))
        out.save('tmp/'+label+str(j//3)+'.png')
        print(seq,flush=True)
if __name__=='__main__' and sys.argv[1]=='review':
    review(sys.argv[2],list(lengths),Asset('out/sw-moves-weigher.glb') if 'final' in sys.argv else None)
