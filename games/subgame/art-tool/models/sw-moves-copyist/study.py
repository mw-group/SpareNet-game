import sys
from choreography import *
from filecheck import File
from proof import Image,draw,bounds,ImageDraw,model
ref=File('refs/sw-copyist.glb')
def study(n,ts,angles=[0,90,-11],w=263,h=280,sil=False):
    out=Image.new('L',(len(ts)*w,len(angles)*h),198)
    for j,t in enumerate(ts):
        r=pose(n,t)
        p=ref.model('writes' if r.size['sheet']>0 else 'stands',frame=r)
        for i,a in enumerate(angles):
            el=[3,3,24][i]
            cen,span=bounds(p,a,el)
            k=min((w-10)/span[0],(h-22)/span[1],200)
            out.paste(draw(p,(w,h),a,el,198,k,2,cen,sil),(j*w,i*h))
            ImageDraw.Draw(out).text((j*w+4,i*h+1),str(round(t,3)),33)
    return out
if __name__=='__main__':
    for n in sys.argv[1:]:
        study(n,np.linspace(0,dur[n],12),w=183,h=220).save('tmp/'+n+'.png')
