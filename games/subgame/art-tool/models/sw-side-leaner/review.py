"""Render actual GLB samples using the flat colour, z-buffer proof camera."""
import sys,io
sys.dont_write_bytecode=True
from glb import File,ref,target
import numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.path.append('refs')
from proof import view
def model(path=target):
    m=File(path)
    m.tex=np.array(Image.open(io.BytesIO(m.texbytes)).convert('RGB'))[::-1]
    return m
def shot(m,P,az,el,w,h,**kw):return view(P,m.F,m.UV,m.tex,w,h,az,el,**kw)
def strips(prefix):
    m=model()
    for mode in ['front','side','hero']:
        w,h=(312,337) if mode!='side' else (218,337)
        cols=6
        bg=(220,216,209)
        film=Image.new('RGB',(w*cols,4*h),bg);d=ImageDraw.Draw(film)
        for i,name in enumerate(m.A):
            for j in range(12):
                p=m.pose(name,j*3.5)
                x=j%cols*w;y=(i*2+j//cols)*h
                if mode=='hero':
                    # eye behind the 1.8 m player at Z=-4.55, 1.05 m above him
                    # looking down at the centre of the actor.
                    el=np.degrees(np.arctan2(2.85-.84,4.55))
                    im=shot(m,p,0,el,w,h,bg=bg,scale=158,focus=(0,0,.84),dist=np.hypot(4.55,2.01))
                elif mode=='side':
                    im=shot(m,p,90 if i==0 else -90,1,w,h,bg=bg,scale=166,focus=(0,-.12,.85))
                else:im=shot(m,p,0,0,w,h,bg=bg,scale=169,focus=(0,0,.85))
                film.paste(im,(x,y))
                d.text((x+6,y+6),('L' if not i else 'R')+'  '+str(j*3.5),font=ImageFont.load_default(size=14),fill='#515155')
                d.line((x,y+h-1,x+w-1,y+h-1),fill='#9d968b')
        film.save('tmp/'+prefix+'-'+mode+'.jpg',quality=95)
        print(mode,flush=True)
if __name__=='__main__':strips(sys.argv[1])
