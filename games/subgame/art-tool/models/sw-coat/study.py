"""Local turntable and close studies of the actual game asset."""
from show import *
def view(items,name='look',w=364,h=800,bg=192,aa=2,cols=5,texture=None):
 canvas=Image.new('RGB',(w*cols,h*((len(items)+cols-1)//cols)),paper(bg))
 if texture:
    studio.tex[id(studio.robe.tex)]=(np.asarray(Image.open(texture)).astype('f')/255)**2.2
 for i,(key,angle,el,*opt) in enumerate(items):
    pose(key)
    span=opt[0] if opt else None
    im=studio.view(w,h,angle,el,span,margin=1.06,aa=aa)
    place(canvas,im,w*(i%cols)+w//2,h*(i//cols))
 canvas.save('tmp/'+name+'.png')
if __name__=='__main__':
 if 'turn' in sys.argv:view([('stand',a,e,1.90) for a,e in [(0,2),(38,4),(90,5),(180,4),(-151,19)]],texture='tmp/ash.jpg')
 if 'run' in sys.argv:view([(k+' '+str(i),a,e) for k in ['run','heavy'] for i,a,e in [(2,158,18),(3,185,13),(4,-60,10),(6,142,15)]],'rush',390,497,162,2,4)
def toile(items=None,name='toile',w=370,h=818,bg=192,aa=2,cols=5):
 from tailor import build
 models=build()
 for i,m in enumerate(models):
    studio.robe.models[i]={'POSITION':m.p/1000,'f':np.arange(m.f.size).reshape(-1,3),'TEXCOORD_0':m.uv.reshape(-1,2)/768,
                          'JOINTS_0':m.j,'WEIGHTS_0':m.v}
    for key in ('POSITION','JOINTS_0','WEIGHTS_0'):
        studio.robe.models[i][key]=studio.robe.models[i][key][m.f.ravel()]
 if items is None:items=[('stand',a,e,1.92) for a,e in [(0,2),(-45,4),(90,6),(180,4),(-157,17)]]
 view(items,name,w,h,bg,aa,cols,'tmp/ash.jpg')
