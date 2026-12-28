"""Compose the ten transparent Workbench passes into one presentation sheet."""
import os,subprocess,shutil
import numpy as np
def sheet():
 magick=shutil.which('magick')
 env={**os.environ,'MAGICK_TEMPORARY_PATH':os.path.abspath('tmp')}
 def run(*cmd):return subprocess.check_output([magick,*cmd],env=env)
 width=1600;height=1024
 yy,xx=np.mgrid[0:height,0:width]
 paper=np.array([248.,245.,236.])+5*np.exp(-((yy-290)/153)**2)[...,None]
 paper-=np.clip((yy-380)/255,0,1)[...,None]*[14,17,21]
 ink=np.array([17.,24.,48.])+np.clip((1040-yy)/400,0,1)[...,None]*[28,42,52]
 canvas=np.where((yy<644)[...,None],paper,ink)
 canvas[644:650]=[52,101,199];canvas[644:650,:214]=[250,177,39];canvas[644:650,214:241]=[245,71,52]
 names=['FRONT','SIDE','BACK','THREE QUARTERS','IDLE','LEAN','AIR','HIT','LEAN','CHEER']
 times=[21,1,5,5,31,20]
 navy='#192644'
 coords=[(170,296),(566,456),(962,294),(1353,435)]
 coords += [(134,217),(400,224),(667,240),(933,188),(1200,239),(1466,214)]
 composite=[];text=[]
 for i,(x,w) in enumerate(coords):
  src='tmp/card%d.png'%i if i<4 else 'tmp/pose%d.png'%(i-4)
  y=550 if i<4 else 895
  dest='tmp/sprite%d.png'%i
  dims=run(src,'-trim','+repage','-filter','Lanczos','-resize',str(w)+'x','-write',dest,'-format','%w %h','info:').decode()
  w,h=map(int,dims.split())
  composite.extend([dest,'-geometry','%+d%+d'%(x-w//2,y-h),'-composite'])
  k=1 if i<4 else .6
  for a,s,t in [(.23,.42,16),(.37,.32,5)]:
   shadow=np.exp(-((xx-x)/(w*s))**2-((yy-y+1*k)/(t*k))**2)*a
   canvas+=(np.array([70,50,49] if i<4 else [1,3,11])-canvas)*shadow[...,None]
 def label(x,y,s,size,color,font='Avenir-Next-Demi-Bold',kerning=2,align='center'):
  text.extend(['-gravity',align,'-font',font,'-kerning',str(kerning),'-pointsize',str(size),'-fill',color,'-annotate','%+d%+d'%(x-800 if align=='center' else 1600-x if align=='east' else x,y-512),s])
 for i,(x,w) in enumerate(coords):
  if i<4:label(x,602,names[i],16,'#364963',kerning=2.4)
  else:
   label(x,937,names[i],20,'#fff6d9',kerning=2.3)
   label(x,968,'%.2f s'%(times[i-4]/24),15,'#8cc9ff',font='Avenir-Next-Medium',kerning=1.2)
 label(138,69,'NIB',74,navy,font='Avenir-Next-Heavy-Italic',kerning=-1,align='west')
 label(1544,70,'3,474 TRIANGLES     /     1024 × 1024 RGB     /     UNLIT',16,'#364963',kerning=1.4,align='east')
 # Winged pen mark
 marks=['-fill','#c3bcab','-draw','rectangle 322,69 930,70','-fill','#264ea2','-draw','roundrectangle 30,57 85,62 2,2 roundrectangle 39,66 84,71 2,2 roundrectangle 49,75 90,80 2,2','-fill',navy,'-draw','circle 93,69 127,69','-fill','#ffbb29','-draw','circle 93,69 121,69','-fill',navy,'-draw','polygon 93,44 106,69 99,83 87,83 80,69 rectangle 86,85 100,88','-fill','#ffbb29','-draw','circle 93,68 97,68 rectangle 92,43 94,68']
 with open('tmp/background.ppm','wb') as f:
  f.write(b'P6\n1600 1024\n255\n')
  f.write(np.clip(canvas+.5,0,255).astype('uint8').tobytes())
 run('tmp/background.ppm',*composite,*marks,*text,'-strip','PNG24:out/sheet.png')
if __name__=='__main__':sheet()
