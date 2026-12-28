"""Unlit turntable plate made from a clean import of the packed GLB."""
import os, math, bpy,numpy as np
from mathutils import Vector,Euler
from math import pi
from deliver import product
def component(scene,mesh,render,angle,elevation,height,width,name,y_offset):
 obj=mesh.evaluated_get(bpy.context.evaluated_depsgraph_get())
 mat=Euler((pi/2-elevation,0,angle)).to_matrix()
 projected=np.array([mat.transposed()@v.co for v in obj.data.vertices])
 lo,hi=projected.min(0),projected.max(0)
 center=mat@Vector((lo+hi)*.5)
 scale=min(height/(hi[1]-lo[1]),width/(hi[0]-lo[0]))
 h,w=[int(np.ceil(a*scale))+6 for a in (hi-lo)[[1,0]]]
 print(name,w,h,round(scale,2))
 file='tmp/plate_'+name
 render(file,w*2,h*2,center,h/scale,angle,elevation)
 img=bpy.data.images.load(os.path.abspath(file+'.png'),check_existing=False)
 rgb=np.empty(w*h*16,dtype='f')
 img.pixels.foreach_get(rgb)
 rgb=rgb.reshape(h*2,w*2,4)[::-1]
 bpy.data.images.remove(img)
 a=rgb[:,:,3:4]
 rgb[:,:,:3]*=a
 return rgb.reshape(h,2,w,2,4).mean((1,3)),(projected[projected[:,1] <lo[1]+.048,0]-(lo[0]+hi[0])/2)*scale
# Compact line lettering, rasterised on the plate at native resolution
alphabet={'R':['06 00 30 41 42 33 03','23 46'],'U':['00 05 16 36 45 40'],'N':['06 00 46 40'],
 'P':['06 00 30 41 42 33 03'],'A':['06 20 46','14 34'],'S':['40 10 01 02 13 33 44 45 36 06'],
 'K':['00 06','40 03.6','12.7 46'],'I':['20 26'],'C':['41 30 10 01 05 16 36 45'],
 'L':['00 06 46'],'D':['06 00 20 31 42 44 35 26 06'],'E':['40 00 06 46','03 3.03'],
 'T':['00 40','20 26'],'H':['00 06','40 46','03 43']}
alphabet['E']=['40 00 06 46','03 33']
def letter(image,text,cx,y0):
 for i,k in enumerate(text):
  x0=round(cx+(i-(len(text)-1)/2)*17)
  img=image[y0-11:y0+11,x0-9:x0+9]
  y,x=np.mgrid[-11:11,-9:9]
  fill=np.zeros(x.shape)
  for chain in alphabet[k]:
   pts=[(float(s[:1])*2.47-4.94,float(s[1:])*2.18-6.54) for s in chain.split()]
   for (a,b),(c,d) in zip(pts,pts[1:]):
    f=np.clip(((x-a)*(c-a)+(y-b)*(d-b))/((c-a)**2+(d-b)**2),0,1)
    fill=np.maximum(fill,np.clip(1.36-np.hypot(x-a-f*(c-a),y-b-f*(d-b)),0,1))
  img+=(np.array([.276,.333,.311])-img)*fill[:,:,None]
def draw(sc,obj,rig,render,action):
 y,x=np.mgrid[:1152,:1600]
 radial=np.exp(-((x-812)/1007)**2-((y%768-309)/541)**2)
 top=np.array([235,234,224])+np.array([11,10,12])*radial[:,:,None]
 low=np.array([204,218,205])+np.array([14,13,14])*np.exp(-((x-800)/964)**2-((y-992)/254)**2)[:,:,None]
 board=(np.where((y<766)[:,:,None],top,low)/255).astype('f')
 board[765:767]*=.937
 def shadow(cx,cy,w,h,s):
  x0,x1=max(0,int(cx-w*3)),min(1600,int(cx+w*3))
  y0,y1=max(0,int(cy-3*h)),min(1152,int(cy+3*h))
  v,u=np.mgrid[y0:y1,x0:x1]
  board[y0:y1,x0:x1]*=1-(s*np.exp(-((u-cx)/w)**2-((v-cy)/h)**2))[:,:,None]
 def place(cx,floor,img,sole,jump=0):
  h,w=img.shape[:2]
  x0=round(cx-w/2);y0=round(floor-h+3-jump)
  ground=cx+float(np.mean(sole))
  k=1 if floor<766 else .56
  shadow(.33*ground+.67*cx,floor-1,167*k,15*k,.084)
  shadow(ground,floor-1,105*k,8*k,.11)
  if jump<3:
   for subset in [sole[sole<np.mean(sole)],sole[sole>=np.mean(sole)]]:
    if len(subset):shadow(cx+(float(np.min(subset))+float(np.max(subset)))/2,floor-1,max(34*k,np.ptp(subset)*.64),5*k,.148)
  tile=board[y0:y0+h,x0:x0+w]
  tile[:]=img[:,:,:3]+tile*(1-img[:,:,3:4])
 for i,(cx,a) in enumerate([(224,0),(592,pi/2),(954,pi),(1370,-.75)]):
  img,sole=component(sc,obj,render,a,.013 if i!=3 else .073,681,409,'turn'+str(i),0)
  place(cx,720,img,sole)
 for i,(name,fr,az,elev,jump) in enumerate([('run',4,.28,.092,0),('pass',2,-.20,.165,0),
    ('kick',6,.79,.096,0),('slide',9,.54,.14,0),('sprint',10,-.83,.21,1),('cheer',8,.33,.08,13)]):
  action(name,fr)
  img,sole=component(sc,obj,render,az,elev,279 if name!='slide' else 244,246,name,0)
  cx=round((i+.5)*1600/6)
  place(cx,1081,img,sole,jump)
  letter(board,name.upper(),cx,1112)
 rgba=np.ones((1152,1600,4),'f')
 rgba[:,:,:3]=board[::-1]
 img=bpy.data.images.new('Proof',width=1600,height=1152,alpha=True)
 img.pixels.foreach_set(rgba.ravel());img.update()
 img.filepath_raw=os.path.abspath('out/sheet.png')
 img.file_format='PNG';img.save()
