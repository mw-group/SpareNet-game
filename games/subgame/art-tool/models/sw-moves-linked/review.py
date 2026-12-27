import os,sys
sys.path.insert(0,os.path.abspath('refs'))
from readback import *
from proof import render
from PIL import Image,ImageDraw,ImageFont
ref=Game('refs/sw-linked.glb')
def portrait(d,sz,ppm,ctr,ang=0,aa=2,black=False,**kw):
    return render(*d,ref.tex,angle=ang,size=sz,ppm=ppm,center=V(*ctr),samples=aa,**kw)
def study():
    img=Image.new('RGB',(1430,1300),'#ada89e')
    for j,(n,ang,ppm,ctr,w,h,x,y) in enumerate([
     ('hangs',0,166,(0,0,3.75),260,1300,0,0),
     ('hangs',90,166,(0,0,3.75),220,1300,260,0),
     ('hangs',180,166,(0,0,3.75),260,1300,480,0),
     ('gather',90,192,(0,-.55,.97),690,470,740,0),
     ('hangs',0,556,(0,0,6.86),690,830,740,470)]):
        im=portrait(ref.read(n),(w,h),ppm,ctr,ang)
        img.paste(im,(x,y),im)
    img.save('tmp/start.png')
if __name__=='__main__':study()
from actions import *
def extract(p,offset=0,hide=False):
    matrices=[]
    for j in ref.joints:
        k=ref.g['nodes'][j]['name'];o=bones[k][1];a,r=p[k]
        transform=np.eye(4);transform[:3,:3]=conv@r@conv;transform[:3,3]=conv@(a-r@o)
        matrices.append(transform)
    v,f,q=ref.read('release' if hide else None,skin=np.array(matrices))
    if not hide:v[:1896]+=offset
    return v,f,q
def panel(name,poses,w,h,sc,ctr,angles=(0,90),aa=2):
    img=Image.new('RGB',(len(poses)*w,h*len(angles)),'#beb9af')
    for j,(p,offset,hide) in enumerate(poses):
        d=extract(p,offset,hide)
        for i,ang in enumerate(angles):
            im=portrait(d,(w,h),sc,ctr,ang,aa)
            img.paste(im,(w*j,h*i),im)
    img.save('tmp/'+name+'.jpg',quality=96)
def first():
    ps=[rest]+[bake(f(t)) for f,t in [(fork,19),(fork,32),(fork,34),(clap,13),(clap,28),(loose,66)]]
    panel('hands',[(x,0,False) for x in ps],309,342,116,(0,-.26,7.11),(0,70))
    for p in ps: print(center(p,3),p['handR'][0],extract(p)[0][:,2].max())
