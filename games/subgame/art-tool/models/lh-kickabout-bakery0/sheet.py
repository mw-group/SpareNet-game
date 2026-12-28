"""Proof the exported GLB in flat Workbench. Composer uses straight sRGB."""
import bpy
import numpy as np
from math import radians
from mathutils import Euler,Vector

def backdrop():
 y,x=np.mgrid[0:1152,0:1600]
 fade=np.square((x-800)/1150)+np.square((y-380)/780)
 tab=np.array([245,243,234])-fade[:,:,None]*np.array([8,8,9])
 tab[768:]=np.array([221,233,222])-np.square((x[768:, :,None]-800)/800)*np.array([6,5,5])-((1152-y[768:,:,None])/384)*np.array([12,12,11])
 tab[767:769]*=.94
 return tab/255
def compose(pic,save,pose,coords,arm,body):
 canvas=backdrop()
 def shadow(x,y,rx,ry,s=.19):
  j,i=np.mgrid[0:1152,0:1600]
  canvas[:]*=1-s*np.exp(-((i-x)/rx)**2-((j-y)/ry)**2)[:,:,None]*np.array([.93,.98,1])
 def put(img,x,y,ink=None):
  h,w=img.shape[:2]
  l=int(round(x-w/2));t=int(round(y-h/2))
  i,j=max(l,0),max(t,0)
  t2,l2=min(t+h,len(canvas)),min(l+w,1600)
  val=img[j-t:t2-t,i-l:l2-l]
  area=canvas[j:t2,i:l2]
  src=val[:,:,:3] if ink is None else ink
  area[:]=area*(1-val[:,:,3:])+src*val[:,:,3:]
 def figure(x,y,w,h,yaw,tilt,px):
  r=Euler((radians(90-tilt),0,radians(yaw))).to_matrix()
  pts=coords()@np.array(r)
  size=(pts.max(axis=0)-pts.min(axis=0))
  px=min(px,(w-10)/size[0],(h-10)/size[1])
  off=(pts.max(axis=0)+pts.min(axis=0))/2
  img=pic(yaw,tilt,w,h,max(w,h)/px,r@Vector(off))
  put(img,x,y-px*size[1]/2)
  print('bounds',int(x-px*size[0]/2),int(x+px*size[0]/2),int(y-px*size[1]),int(y))
 arm.data.pose_position='REST'
 bpy.context.view_layer.update()
 for x,yaw,tilt in [(245,0,0),(596,90,0),(945,180,0),(1370,42,4)]:
  shadow(x,715,190,25,.092)
  shadow(x,718,93,9,.17)
  figure(x,717,510,750,yaw,tilt,361)
 poses=[('run',13,-23,9),('catch',4,35,13),('kick',5,-18,5),('slide',9,56,3),('diveL',5,16,10),('cheer',12,7,4)]
 for i,(name,f,yaw,tilt) in enumerate(poses):
  x=(i+.5)*1600/6
  pose(name,f)
  shadow(x,1081,99,11,.1)
  if name not in ('diveL','cheer','slide'):shadow(x,1081,66,6,.13)
  figure(x,1082 if name not in ('diveL','cheer') else (1042 if name=='diveL' else 1077),266,294,yaw,tilt,181 if name=="slide" else 151)
 body.hide_render=True
 txt=bpy.data.curves.new('Captions','FONT')
 txt.align_x='CENTER'
 txt.align_y='CENTER'
 txt.space_character=1.22
 txt.size=22
 label=bpy.data.objects.new('Captions',txt)
 bpy.context.scene.collection.objects.link(label)
 for i,(name,*_) in enumerate(poses):
  txt.body='DIVE' if name=='diveL' else name.upper()
  bpy.context.view_layer.update()
  im=pic(0,90,220,40,220,(0,0,0))
  put(im,1600*(i+.5)/6,1110,np.array([.30,.377,.354]))
 save(np.dstack([canvas,np.ones((1152,1600))]),'out/sheet.png')
