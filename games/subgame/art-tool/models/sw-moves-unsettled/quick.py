import sys
sys.path.insert(0,'refs')
from proof import *
from PIL import ImageFont
g=File('refs/sw-unsettled.glb')
r=Renderer(g)
m=r.m
np.savez('tmp/layout.npz',ids=r.ids,f=r.ids[g.f])
def page(poses,file,views=[(0,10),(90,0),(-33,34)],w=400,h=240,cols=1,aa=2):
    img=Image.new('RGB',(w*len(views)*cols,h*((len(poses)+cols-1)//cols)),'#d4d1c6')
    dr=ImageDraw.Draw(img)
    for i,(n,o) in enumerate(poses.items()):
        p=r.skin(o) if hasattr(o,'skin') else o
        for j,view in enumerate(views):
            x=(i%cols*len(views)+j)*w;y=(i//cols)*h
            im=r.show(p,(w-10,h-12),*view,aa=aa)
            img.paste(im,(x+5,y+6),im)
            if j==0:dr.text((x+5,y+4),n,font=ImageFont.truetype('Avenir.ttc',15),fill='#251e19')
    img.save('tmp/'+file+'.jpg',quality=94)
if __name__=='__main__':
    page({'rest':g.pose()[0],'lies':g.pose('lies')[0],**{n:stress(n,m) for n in ['rise','hold','hang','sink','still']}},'orig')
