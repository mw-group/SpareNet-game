"""Unlit dailies straight from the GLB. 36 exposures per action and a
shared camera for the black warning tests. Positive Y points at the player."""
from check import *
filenames=['front','profile','player']
def project(P,a,e,perspective=False):
    q=P@camera(a,e)
    if perspective:
        o=v(0,0,1.075)@camera(a,e)
        dst=6/cos(radians(e))
        q[:,:2]=o[:2]+(q[:,:2]-o[:2])*dst/(dst+o[2]-q[:,2,None])
    return q
def plates(gl):
    T,U=setup(gl)
    W,H=244,246
    seqs={n:[arr(gl,n,t,True) for t in np.linspace(0,dur,12)] for n,dur in lengths.items()}
    for view,(a,e) in zip(filenames,[(0,4),(90,4),(6,20)]):
        sheet=Image.new('L',(W*12,H*len(lengths)),184)
        for r,(n,seq) in enumerate(seqs.items()):
            pts=[project(p,a,e,view=='player')@camera(0,0).T for p in seq]
            Q=np.vstack(pts)@camera(0,0)
            lo,hi=Q[:,:2].min(0),Q[:,:2].max(0)
            ppm=np.min(v(W-6,H-27)/(hi-lo))
            for j,p in enumerate(pts):
                im=draw(p,T,U,gl.tex,0,0,(W,H),bg=187 if r%2==0 else 163,aa=2,ppm=ppm,centre=(lo+hi)*.5)
                ImageDraw.Draw(im).text((5,3),n+'    %.2f'%(j*lengths[n]/330),fill=34,font=ImageFont.load_default(13))
                sheet.paste(im,(j*W,r*H))
        sheet.save('tmp/'+view+'.png')
        sheet.resize((1560,1442),Image.Resampling.LANCZOS).save('tmp/'+view+'-small.png')
    names=[('notice',0),('pour',21),('scoop',13),('scoop-empty',13)]
    seq=[project(arr(gl,n,t,True),6,20,True) for n,t in names]
    Q=np.vstack(seq)
    lo,hi=Q[:,:2].min(0),Q[:,:2].max(0)
    sheet=Image.new('L',(1584,420),248)
    masks=[]
    for i,q in enumerate(seq):
        paint,alpha=draw(q@camera(0,0).T,T,U,gl.tex,0,0,(396,420),aa=2,ppm=min(v(390,410)/(hi-lo)),centre=(lo+hi)/2,mask=True)
        sheet.paste(0,(396*i,0,396*i+396,420),alpha)
        masks.append(np.array(alpha)>127)
    sheet.save('tmp/black.png')
    print('Silhouette intersection / union at 6m')
    for i,m in enumerate(masks):
        print(names[i],[(m&a).sum().item()/(m|a).sum().item() for a in masks])
if __name__=='__main__':plates(Read('out/sw-moves-ladler.glb'))
