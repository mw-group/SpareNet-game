from pixels import *
from control import *
from PIL import Image
def trial(names,show=True,detail=False,sz=390):
 r=bind();m=build_body(r);b=build_bundle(r)
 atlas=np.array(Image.open('tmp/wash.jpg'))
 im=Image.new('L',(sz*3,round(sz*.82)*((len(names)+2)//3)),180)
 for j,(name,t,a) in enumerate(names):
  p=solve(r,name,t);M=transforms(p,r)
  P=deform(m,M);Q=deform(b,M)
  hard=name not in duration
  print(name,t,'low',P[680:].min(0).round(2),'high',P[680:].max(0).round(2),crosses(m,b if not hard else None,P,Q,detail),flush=True)
  if show:
   ps=P if hard else np.vstack([P,Q]);fs=m.f if hard else np.vstack([m.f,b.f+len(P)]);uv=m.uv if hard else np.vstack([m.uv,b.uv])
   frame=image(ps,fs,uv,atlas,(sz*2,round(sz*.82)*2),a,9,sz*.315,v(0,-.24 if not hard else -.64,1.98))
   im.paste(Image.fromarray(np.where(frame<0,175,frame).clip(0,255).astype('uint8')).resize((sz,round(sz*.82)),Image.Resampling.LANCZOS),(sz*(j%3),round(sz*.82)*(j//3)))
 if show:im.save('tmp/trial.png')
if __name__=='__main__':
 trial([('sits',0,0),('sits',61,0),('sits',92,33),('sits2',0,0),('sits2',42,90),('turns',29,0)])
