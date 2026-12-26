from poses import *
from look import *
from review import File
src=File('refs/sw-turntaker.glb')
def film(names,tag='pose',w=212,h=233,angles=(0,90),sil=False):
    im=Image.new('L',(w*len(names),h*len(angles)),186)
    draw=ImageDraw.Draw(im)
    for i,(name,t) in enumerate(names):
        f=do(name,t);obs=mesh(f)
        for j,a in enumerate(angles):
            pic=shot(obs,src.atlas,w,h-16,a,5 if a!=91 else 68,bg=185,sil=sil,aa=2)
            im.paste(pic,(w*i,h*j))
            draw.text((i*w+6,(j+1)*h-15),name+' / '+str(t),fill=40)
        p=np.vstack([p for p,_,_ in obs])
        print(name,t,'z',np.round([p[:,2].min(),p[:,2].max()],3),'y',np.round([p[:,1].min(),p[:,1].max()],3))
    im.save('tmp/'+tag+'.png')
if __name__=='__main__':
 film([('bump',12),('bump2',12),('bump',26),('bump2',26),('swing',18),('swing2',18),('swing',31)],'strike',248,345,(0,90,35))
 film([('notice',13),('notice2',13),('hurt',6),('hurt2',6),('open',66),('killed',20),('killed2',48)],'gesture',248,330,(0,90,-42))
