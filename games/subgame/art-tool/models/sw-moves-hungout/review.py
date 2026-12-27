from raster import *
from motions import *
import os
def film(name,V,pl,label,ss=2,size=204,rows=((0,0,0),(90,0,0),(8,16,6))):
    h=int(1.46*size)
    pic=Image.new('L',(size*len(V),h*len(rows)),121)
    for row,(a,e,d) in enumerate(rows):
        P=project(V,a,e,distance=d)
        zoom=min((h-17)/2.6,(size-6)/(2*abs(P[:,:,0]).max()),(h-18)/(2*abs(P[:,:,1]).max()))
        for i,v in enumerate(V):
            x=i*size;y=h*row
            if (i+row)%2:pic.paste(114,(x,y,x+size,y+h))
            pic.paste(134,(x,round(y+h/2+zoom*1.25),x+size,round(y+h/2+zoom*1.25)+1))
            paste(pic,render(pl,v,size,h,zoom,a,e,distance=d,ss=ss),x,y)
    pic.save('tmp/'+label+name+'.png')
def ink(pl,P,label):
    pic=Image.new('L',(1380,455),240)
    for i,v in enumerate(P):paste(pic,render(pl,v,460,455,150,6,10,distance=6,black=True,ss=2),460*i,0)
    pic.save('tmp/'+label+'ink.png')
if __name__=='__main__':
    import sys
    tag=sys.argv[1];pl=File()
    ink(pl,pl.solved([still(),drop(20),slap(13)]),tag)
    for n in (sys.argv[2:] or lengths):
        times=np.linspace(0,lengths[n],12)
        V=pl.solved([action(n,t) for t in times])
        film(n,V,pl,tag,ss=2)
        print(n,V[:,:,2].min(),flush=True)
