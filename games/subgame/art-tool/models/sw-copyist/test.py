from motion import *
from proof import base,model,draw,Image
from check import crosses
def examine(m,img,poses,name,w=320,h=375):
    out=Image.new('L',(w*min(4,len(poses)),h*((len(poses)+3)//4)))
    for i,(f,a,el,center,scale,sheet) in enumerate(poses):
        p=model(m,img,f,sheet)
        print('extents',p[0].min(0).round(3),p[0].max(0).round(3),'err mm',{b:round(1000*q) for b,q in f.error.items()},flush=True)
        print(crosses(m[0],p[0][:len(m[0].verts)]),flush=True)
        print({b:f.p[b].round(2).tolist() for b in ('shinR','shinL','foreR','penR','tipR','penL','tipL')})
        out.paste(draw(p,(w,h),a,el,bg=183,scale=scale,cen=center),(w*(i%4),h*(i//4)))
    out.save('tmp/'+name+'.png')
if __name__=='__main__':
    m,img=base()
    examine(m,img,[(writing(t),a,l,v(0,.18,.48),217,1) for t,a,l in [(0,0,14),(20,90,4),(30,47,29),(46,-50,26),(63,27,15),(72,-86,12),(84,168,11),(82,13,55)]],'seated')
