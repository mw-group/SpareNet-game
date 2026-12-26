"""Rebuild the presentation from the embedded GLB data. All samples unlit."""
from preview import *
import PIL
print('Unlit sheet',sys.executable,PIL.__version__,np.__version__)
W=1600
dark=(38,37,35);paper=(208,203,193);chalk=(238,235,226)
gray=(166,162,155)
out=Image.new('RGB',(W,2800),paper)
def text(x,y,txt,size=14,gap=2,color=dark,align=0):
 f=ImageFont.load_default(size*3)
 track=gap*3;length=int(sum(f.getlength(c)+track for c in txt))
 layer=Image.new('RGBA',(length+4,size*5),(0,0,0,0))
 dx=0
 for c in txt:
  ImageDraw.Draw(layer).text((dx,0),c,font=f,fill=color)
  dx+=f.getlength(c)+track
 layer=layer.crop(layer.getbbox())
 layer=layer.resize((max(1,layer.width//3),max(1,layer.height//3)),Image.Resampling.LANCZOS)
 out.paste(layer,(int(x-layer.width*align),int(y-layer.height*.5)),layer)
def strip(y,h,col):
 ImageDraw.Draw(out).rectangle((0,y,W,y+h-1),fill=col)
def check(im,bg):
 p=np.array(im).astype(float)
 border=np.vstack([p[0],p[-1],p[:,0],p[:,-1]])
 if np.max(abs(border-bg))>9:print('At border',np.sum(np.max(abs(border-bg),axis=1)>9))
def orthographic(P,w,h,bg,az,el,height,aimZ,aimY=0,xcenter=None):
 R=yaw(az)@pitch(-el)
 V=transform_rows(np.concatenate([p[0] for p in P]),R)
 x=(V[:,0].max()+V[:,0].min())*.5 if xcenter is None else xcenter
 aim=np.array([0,aimY,aimZ])+R[:,0]*(x-aimY*R[1,0])
 im=render(P,(w,h),bg,aim,height,az,el,aa=3)
 check(im,bg)
 return im
def frame(n,i):return pose(sample(clips,n,float(i)/30))
strip(0,68,dark)
text(31,34,'ONE STEP AHEAD',28,4,chalk)
nf=sum(len(x[4]) for x in parts)//3
text(W-32,34,'SW-AHEAD      /      1.82 M      /      '+f'{nf:,}'+' TRIANGLES',15,2,paper,1)
# the same quiet standing pose and scale on a common baseline
P=pose(neutral())
y=68;h=724;tx=0
for w,az,label in [(412,0,'FRONT'),(328,-90,'PROFILE'),(411,180,'BACK'),(449,-37,'THREE QUARTERS')]:
 out.paste(orthographic(P,w,h,paper,az,0,1.984,.912),(tx,y))
 text(tx+w/2,y+h+6,label,14,2,align=.5)
 tx+=w
y+=h+40
strip(y,39,dark)
text(24,y+20,'AT THE GATE      /      2.5 M',14,2,chalk)
text(1098,y+20,'PORTRAIT',14,2,chalk)
y+=39;h=438
for j,bg in enumerate([(0,0,0),(131,129,125),(238,235,226)]):
 eye=np.array([0,2.5,1.63]);aim=np.array([0,.26,.42])
 el=degrees(atan2(eye[2]-aim[2],eye[1]-aim[1]))
 im=render(frame('talk',22),(360,h),bg,aim,1.78,0,el,norm(eye-aim),aa=4)
 check(im,bg)
 out.paste(im,(360*j,y))
out.paste(render(frame('talk',4),(520,h),(121,117,112),(.015,-.015,.801),.39,-19,5,aa=3),(1080,y))
y+=h
# display eight actual samples at unequally spaced key moments of the performance
for row,(n,times,az,el) in enumerate([('stay',[0,19,32,50,78,104,137,159],-21,14),('talk',[0,22,35,47,61,79,90,106],3,12),('stand',[0,9,15,22,29,37,48,60],-23,6),('flinch',[0,5,8,14,19,24,29,36],19,7)]):
 bg=[(185,180,172),paper][row%2]
 strip(y,39,dark);text(23,y+20,n.upper(),14,2,chalk)
 length=f'{clips[n][0]:.1f} S'
 text(1577,y+20,('LOOP     /     ' if row<2 else '')+length+'     /     30 FPS',13,2,paper,1)
 y+=39;h=286 if n=='stand' else 212
 strip(y,h+30,bg)
 frames=[frame(n,t) for t in times]
 R=yaw(az)@pitch(-el)
 clouds=[transform_rows(np.concatenate([p[0] for p in P]),R) for P in frames]
 height=max(max(np.ptp(v[:,0]) for v in clouds)*h/184,2.02 if row==2 else 1.31)
 for j,(P,t,v0) in enumerate(zip(frames,times,clouds)):
  im=orthographic(P,200,h,bg,az,el,height,.906 if row==2 else .462,.225)
  out.paste(im,(j*200,y))
  text(100+j*200,y+h+5,'%03d'%t,12,1,(81,78,73),.5)
 y+=h+30
out.crop((0,0,W,y)).save('out/sheet.png')
print('sheet',W,y)
