from studio import image
import numpy as np,os,bpy,blf,imbuf
def load(name):
 im=bpy.data.images.load(os.path.abspath('tmp/'+name+'.png'),check_existing=False)
 im.colorspace_settings.name='Non-Color'
 w,h=im.size
 a=np.empty(h*w*4,dtype='f')
 im.pixels.foreach_get(a)
 a=a.reshape(h,w,4)[::-1]
 bpy.data.images.remove(im)
 return a

def backdrop():
 # Real-size crop of the painted station plate, defocused behind the player.
 a=load('../art/station')
 h,w=a.shape[:2]
 y=(h-846)//2;x=(w-1504)//2
 im=a[y:y+846,x:x+1504,:3].reshape(423,2,752,2,3).mean((1,3))
 for r in [2,2,2]:
  for axis in (0,1):
   pad=[(0,0)]*3;pad[axis]=(r+1,r)
   pre=np.pad(im,pad,mode='edge').cumsum(axis)
   im=(np.take(pre,range(2*r+1,pre.shape[axis]),axis=axis)-np.take(pre,range(pre.shape[axis]-2*r-1),axis=axis))/(2*r+1)
 return 231*im**.86+[23,27,30]+np.random.default_rng(382).normal(0,.96,(*im.shape[:2],1))
def assemble(high,low,shots):
 paper=(224,221,210);ink=(27,33,34);warm=(230,154,73)
 mute=(164,174,167);dark=(83,90,89)
 H=4178;W=1600
 sheet=np.empty((H,W,3),'f');sheet[:]=ink
 sheet[140:944]=paper;sheet[944:1748]=[213,211,200]
 sheet[29:111,40:46]=warm
 drawing=[]
 def text(x,y,words,size,color=paper,right=False,bold=False):
  drawing.append((x,y,words,size,color,right,bold))
 def composite(name,x,y,bg=None):
  a=load(name)
  h,w=np.array(a.shape[:2])//2
  sub=sheet[y:y+h,x:x+w]
  if bg is not None:sub[:]=bg
  pic=(a[:,:,:3]*a[:,:,3:]*255).reshape(h,2,w,2,3).mean((1,3))
  alpha=a[:,:,3:].reshape(h,2,w,2,1).mean((1,3))
  sub[:]=sub*(1-alpha)+pic
 text(67,79,'CANYON STATION',63,bold=True)
 text(72,111,'E Q U I P M E N T      /      P O L I C E    S M G',15,warm)
 text(1555,62,'FIELD STUDIES    02',25,right=True)
 text(1555,103,'2 MODELS    /    1 ATLAS    /    4096 PX',16,mute,True)
 for row,(label,parts,prefix,role) in enumerate([('vm-smg-police',high,'','FIRST PERSON'),('w-smg-police',low,'w-','WORLD')]):
  top=140+row*804
  sheet[top+22:top+48,41:80]=ink
  text(50,41+top,'0'+str(row+1),16)
  text(94,43+top,label,29,ink,bold=True)
  count=sum(len(p.tri) for p in parts)
  text(1555,42+top,f'{role}     /     {count:,}  TRIANGLES     /     ALL MAPS',16,dark,True)
  sheet[top+64,40:1560]=[159,161,154]
  for x in (45,800,1555):
   sheet[top+58:top+71,x]=dark;sheet[top+64,x-6:x+7]=dark
  for side,x in [('left',40),('right',808)]:composite(prefix+side,x,top+69)
  sheet[top+428,40:1560]=[166,166,157]
  text(42,top+455,'BASE COLOUR ONLY',16,dark)
  text(1555,top+455,'UNLIT',16,dark,True)
  for side,x in [('left',40),('right',808)]:composite(prefix+'flat-'+side,x,top+455)
 text(41,1809,'DETAILS',32,bold=True)
 text(1555,1806,'REAR SIGHT     /     COCKING HANDLE     /     STOCK WRAP',16,paper,True)
 for j,name in enumerate(['rear-detail','vent-detail','tape-detail']):
  composite(name,40+j*516,1834,(125,132,128))
 text(41,2186,'PLAYER VIEW',33,bold=True)
 text(1555,2184,'POLICE     /     65°  VERTICAL     /     16 : 9     /     30 FPS',16,paper,True)
 bg=backdrop()
 for i,((key,f),label) in enumerate(zip(shots,['Idle','Run','Fire','Aim','Reload   /   Magazine out','Reload   /   Seating','Reload empty   /   Charging','Look'])):
  x=40+(i%2)*768;y=2218+(i//2)*480
  composite(key+str(f),x,y,bg)
  text(x,y+449,'0'+str(i+1),16,warm)
  text(x+36,y+450,label,20)
  text(x+750,y+449,'F  %02d'%f,15,mute,True)
 image('tmp/base.png',np.clip(sheet[::-1],0,255))
 buf=imbuf.load(os.path.abspath('tmp/base.png'))
 with blf.bind_imbuf(0,buf):
  for x,y,words,size,color,right,bold in drawing:
   blf.size(0,size)
   blf.color(0,*[c/255 for c in color],1)
   if right:x-=blf.dimensions(0,words)[0]
   for j in range(1+int(bold)):
    blf.position(0,x+j,H-y,0);blf.draw_buffer(0,words)
 imbuf.write(buf,filepath=os.path.abspath('out/sheet.png'))
