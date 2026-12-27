"""Publication artwork. All images come from the delivery, at actual playback
times, through the unlit perspective and orthographic cameras in refs/draw."""
from reels import *
from functools import lru_cache
from asset import Asset,path
ink=(29,28,26);ash=(62,61,56);linen=(233,228,216);sand=(191,184,171)
bone=(245,241,231);rouge=(142,57,31);gold=(233,165,126)
@lru_cache(None)
def face(kind,size):
 try:return ImageFont.truetype(kind,size)
 except OSError:return ImageFont.load_default(size=size)
def sheet(m):
 W=1600
 out=Image.new('RGB',(W,3000),linen);dr=ImageDraw.Draw(out)
 def rect(x,y,w,h,c):
  dr.rectangle((x,y,x+w-1,y+h-1),c)
 def txt(x,y,s,size=14,color=ink,anchor='l',track=2,kind='Arial Bold'):
  f=face(kind,size)
  width=sum(f.getlength(c) for c in s)+(len(s)-1)*track
  x-=dict(l=0,r=1,c=.5)[anchor]*width
  for ch in s:
   dr.text((round(x),round(y)),ch,font=f,fill=color,anchor='lm')
   x+=f.getlength(ch)+track
 def picture(n,t,x,y,w,h,scale,a=0,e=0,c=(-30,490,1050),dist=None,sil=False,mask=False,ss=2):
  p=m.frame(n,t)
  im=still(m,p,w,h,(a,e,c,dist,w/scale),ss,sil,mask)
  paste(out,im,x,y)
 rect(0,0,W,110,ink)
 txt(30,56,'The Listener',74,linen,track=1,kind='Baskerville')
 txt(1571,42,'WALL FIGURE     /     MOTION SET',16,gold,'r',3)
 txt(1571,76,'6 ACTIONS     /     30 FPS     /     UNLIT',14,linen,'r',2,'Helvetica')
 rect(0,110,W,427,sand)
 for x,w,a,s in [(0,356,0,'FRONT'),(356,225,-90,'PROFILE'),(581,356,180,'BACK'),(937,388,35,'THREE QUARTERS')]:
  picture('knock',0,x,119,w,362,.163,a,0)
  txt(x+w*.5,505,s,13,ink,'c')
 rect(1325,110,275,427,ash)
 for y,t,name in [(122,0,'LISTENS'),(316,23,'KNOCK')]:
  picture('knock',t,1327,y,270,166,.059,0,10,(-144,500,1020),6000,ss=4)
  txt(1462,y+176,name+'    /    6 M',12,linen,'c')
 # Close views at contact. The first one is deliberately large enough to read the lips.
 rect(0,537,W,311,ink)
 for n,t,x,w,scale,c,a,e in [
    ('knock',86,0,573,.69,(-53,530,1220),-8,3),
    ('die',36,576,529,.56,(211,547,1411),6,4),
    ('die',84,1108,492,.58,(-97,722,904),-9,0)]:
  picture(n,t,x,537,w,311,scale,a,e,c)
 rect(0,848,W,41,ink)
 for x,s in [(20,'KNOCK     /     HUSH'),(596,'DIE     /     COVER'),(1128,'DIE     /     RELEASE')]:
  txt(x,869,s,12,bone)
 # Keep the wall for the full outline check, then show the moving parts alone.
 rect(0,889,W,319,linen)
 labels=['AT REST','KNOCK    /    0.45 S','HELD    /    1.32 S','PROFILE','RELIEF','CONTACT']
 for j,t in enumerate((0,13.5,39.6,28,28,42)):
  x=round(j*W/6);w=round((j+1)*W/6)-x
  a=[0,0,0,-90,0,-66][j]
  c=(-164,550,1110) if j<3 or j==4 else (0,845,1090)
  if j==4:rect(x,889,w,319,(219,209,191))
  picture('knock',t,x,896,w,267,.101,a,10 if j<3 else 0,c,6000 if j<3 else None,True,j==4,ss=3)
  txt(x+w/2,1182,labels[j],12,rouge if j in (1,2) else ink,'c',1)
 y=1208
 # Twelve equally spaced poses, including both endpoints.
 for j,(n,length) in enumerate(clips.items()):
  rect(0,y,W,46,ink)
  txt(23,y+24,'0'+str(j+1),15,gold)
  txt(80,y+24,n,26,bone,track=1,kind='Baskerville')
  txt(1575,y+24,'%.2f S'%(length/30),15,bone,'r')
  event=['HOLD   0.60 – 1.32     /     HIT   1.40 – 1.50','EAR LIFT','PALM UP   0.50','THRUST   0.60 – 1.05','EAR FIRST','COVER   1.20     /     SINK   2.80'][j]
  txt(1400,y+24,event,12,linen,'r',2,'Helvetica')
  y+=46
  a,e,scale,c=[(19,8,.057,(-82,650,1075)),(2,5,.066,(-44,517,1041)),(12,5,.062,(-77,512,1030)),(-14,5,.062,(-70,521,1040)),(-23,4,.064,(-34,505,1040)),(4,3,.066,(-40,540,1031))][j]
  for i,t in enumerate(np.linspace(0,length,12)):
   x=round(i*W/12);w=round((i+1)*W/12)-x
   rect(x,y,w,187,[(198,191,178),(205,199,187)][i%2])
   picture(n,t,x,y,w,159,scale,a,e,c,ss=3)
   txt(x+w/2,y+171,'%.2f'%(t/30),12,ash,'c',1,'Menlo')
  y+=187
 # Actual onset, separate from the uniformly sampled strip.
 rect(0,y,W,44,rouge)
 txt(23,y+23,'KNOCK     /     FLOOR CONTACT',14,bone)
 txt(1575,y+23,'FRAME     39.6 – 45',13,bone,'r')
 y+=44
 for i,t in enumerate((39.6,40.5,41,41.5,41.75,42,45)):
  x=round(i*W/7);w=round((i+1)*W/7)-x
  rect(x,y,w,260,(200,193,180) if t!=42 else (225,206,184))
  picture('knock',t,x,y,w,231,.086,72,3,(-112,825,1118))
  txt(x+w/2,y+240,('%g'%t)+('   HIT' if t==42 else ''),13,rouge if t==42 else ink,'c',1,'Menlo')
 y+=260
 out=out.crop((0,0,W,y))
 out.save('out/sheet.png')
 out.resize((1000,round(y*1000/W)),Image.Resampling.LANCZOS).save('tmp/sheet-review.jpg',quality=96)
 print('sheet',out.size,flush=True)
if __name__=='__main__':sheet(Asset(path).texture())
