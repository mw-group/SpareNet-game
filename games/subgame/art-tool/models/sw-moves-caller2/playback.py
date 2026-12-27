"""Optional local motion proof. The third view applies game yaw and plays in reverse."""
from finish import font,ink,paper,cream,rail
from review import shot,paste
from PIL import Image,ImageDraw
from pathlib import Path
import numpy as np

def playback():
    # The combined performance returns to frame zero every twelve seconds.
    layout=[(316,'idle',120,'idle','4.00 s'),(320,'turn',36,'turn','1.20 s'),(408,'turn',37,'turn','±60°/s in game')]
    base=Image.new('RGB',(1044,588),ink)
    d=ImageDraw.Draw(base)
    ox=0;seq=[]
    for j,(w,name,T,title,length) in enumerate(layout):
        d.rectangle((ox,0,ox+w-1,523),fill=[paper,rail,paper][j])
        d.text((ox+25,553),title,anchor='lm',font=font(36,-3),fill=cream)
        d.text((ox+w-23,556),length,anchor='rm',font=font(16,2),fill=cream)
        clip=[]
        for t in range(T):
            ang,el,ctr=[(20,3,(.005,-.17,.75)),(-9,5,(.067,-.14,.75)),(36-t*2,8,(0,0,.75))][j]
            im=shot(name,t,ang,el,w,524,310,ctr=ctr,aa=2)
            clip.append(im)
        if j==2:clip.extend(clip[-2:0:-1])
        ox+=w
        seq.append(clip)
        print('view',j+1,len(clip),flush=True)
    def frames():
        for i in range(360):
            page=base.copy();x=0
            for j,clip in enumerate(seq):
                im=clip[i%len(clip)]
                paste(page,im,x,0)
                x+=im.width
            yield page
    it=frames()
    next(it).save('tmp/caller-playback.webp',append_images=list(it),save_all=True,loop=0,
                  duration=np.diff(np.round(np.arange(361)*1000/30)).astype(int).tolist(),quality=90,method=3)
    result=Image.open('tmp/caller-playback.webp')
    print(result.size,result.n_frames,Path('tmp/caller-playback.webp').stat().st_size)
    result.seek(78);result.save('tmp/playback-check.png')
if __name__=='__main__':playback()
