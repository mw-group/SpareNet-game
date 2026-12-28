# Contact sheet rendered from the round-tripped file. No external fonts or libraries.
rig.data.pose_position='REST'
s.cycles.samples=4
fac=3
W0,H0=1600,1216
paper=np.full((H0,W0,3),[245,248,251],np.float32)
paper[:545]=np.linspace([255,255,255],[230,239,245],545,dtype=np.float32)[:,None]
paper[77:79,40:-40]=[195,211,219]
paper[544:546]=[188,206,216]
paper[879:880,40:-40]=[193,207,216]
for x0 in [533,1066]:paper[574:1180,x0]=[197,211,219]
def render_cell(name,angle,elev,cx,cy,w,h,span,target):
 shot('sheet_'+name,angle,elev,w*fac,h*fac,span,target)
 path=root+'/tmp/sheet_'+name+'.png'
 im=bpy.data.images.load(path,check_existing=False)
 px=np.empty(w*h*fac*fac*4,'f');im.pixels.foreach_get(px)
 px=px.reshape((h*fac,w*fac,4))[::-1]
 bpy.data.images.remove(im)
 rgb=np.clip(px[:,:,:3],0,1)
 rgb*=255
 a=px[:,:,3:4]
 pix=(rgb*a).reshape(h,fac,w,fac,3).mean((1,3))
 alpha=a.reshape(h,fac,w,fac,1).mean((1,3))
 patch=paper[cy-h//2:cy+(h+1)//2,cx-w//2:cx+(w+1)//2]
 patch[:]=patch*(1-alpha)+pix
 print('sheet',name,alpha[0].max(),alpha[-1].max(),alpha[:,0].max(),alpha[:,-1].max())
# Stroke alphabet, normalized to 8 x 10
glyph={
 'A':'0,10 4,0 8,10|1,7 7,7','B':'0,0 0,10 5,10 7,9 7.6,7.5 7,6 5,5 0,5|0,0 5,0 6.5,.6 7.2,2.5 6.5,4 5,5',
 'C':'7.4,1.3 6,.4 4,0 2,.4 .6,2 0,4 0,6 .6,8 2,9.6 4,10 6,9.6 7.4,8.6',
 'D':'0,0 0,10 3.5,10 5.5,9.6 7,8.5 7.8,6.5 7.8,3.5 7,1.5 5.5,.4 3.5,0 0,0',
 'E':'7.2,0 0,0 0,10 7.2,10|0,5 6.5,5','F':'7.2,0 0,0 0,10|0,5 6.5,5',
 'G':'7.5,1.2 6,.3 4,0 2,.4 .6,2 0,4 0,6 .6,8 2,9.6 4,10 6.1,9.6 7.6,8.7 7.6,5.5 4.5,5.5',
 'H':'0,0 0,10|7.8,0 7.8,10|0,5 7.8,5','I':'0,0 0,10','L':'0,0 0,10 7,10',
 'M':'0,10 0,0 4.5,7 9,0 9,10','N':'0,10 0,0 7.8,10 7.8,0',
 'O':'4,0 2,.4 .6,2 0,4 0,6 .6,8 2,9.6 4,10 6,9.6 7.4,8 8,6 8,4 7.4,2 6,.4 4,0',
 'P':'0,10 0,0 4.6,0 6.5,.7 7.2,2 7.2,3.8 6.5,5.1 4.6,5.8 0,5.8',
 'Q':'4,0 2,.4 .6,2 0,4 0,6 .6,8 2,9.6 4,10 6,9.6 7.4,8 8,6 8,4 7.4,2 6,.4 4,0|5.6,7.3 8.8,10.5',
 'R':'0,10 0,0 4.6,0 6.5,.7 7.2,2 7.2,3.7 6.5,5 4.6,5.6 0,5.6|4,5.6 7.6,10',
 'S':'7.2,1.1 5,.1 3,0 1,.8 .3,2 .4,3.5 1.8,4.5 5.7,5.5 7,6.5 7.2,8 6.4,9.2 4.4,10 2.2,9.9 0,8.8',
 'T':'0,0 8,0|4,0 4,10','U':'0,0 0,6.6 .5,8.3 2,9.6 4,10 6,9.6 7.5,8.3 8,6.6 8,0',
 'V':'0,0 4,10 8,0','W':'0,0 2.8,10 5.8,0 8.8,10 11.6,0','Y':'0,0 4,5 8,0|4,5 4,10',
 '0':'3.4,0 1.5,.6 .4,2 0,5 .4,8 1.5,9.4 3.4,10 5.3,9.4 6.4,8 6.8,5 6.4,2 5.3,.6 3.4,0',
 '2':'0,1.7 1.4,.4 3,0 5.3,.3 6.5,1.4 6.6,3.1 6,4.4 0,10 7,10','/':'0,10 4,0'}
def typeset(label,x,y,ht,color,tracking=.35,italic=0,weight=.136,center=True):
 strokes=[];cursor=0
 for char in label:
  if char==' ':cursor+=ht*.48;continue
  m=0
  for path in glyph[char].split('|'):
   p=np.array([list(map(float,c.split(','))) for c in path.split()])*(ht/10)
   m=max(m,np.max(p[:,0]))
   p[:,0]+=cursor+(ht-p[:,1])*italic
   strokes.append(p)
  cursor+=m+ht*tracking
 width=cursor-tracking*ht
 if center:x-=width*.5
 for p in strokes:
  p+=[x,y-ht/2]
  for a,b in zip(p,p[1:]):
   start=np.floor(mn(a,b)-ht*weight-1).astype(int);end=np.ceil(mx(a,b)+ht*weight+1).astype(int)
   Y,X=np.mgrid[start[1]:end[1],start[0]:end[0]]
   d=b-a
   t=sat(((X-a[0])*d[0]+(Y-a[1])*d[1])/(d@d))
   opacity=sat(.5+ht*weight*.5-rt((X-a[0]-d[0]*t)**2+(Y-a[1]-d[1]*t)**2))[:,:,None]
   paper[Y,X]+=(col(color)-paper[Y,X])*opacity
 return width
for j,color in enumerate(['ffbd11','00beba','007f88']):
 for row in range(32):
  x0=37+j*17+(32-row)*.29
  for i in range(14):
   t=int(x0)+i
   a=sat(mn(t+1-x0,x0+12-t))
   paper[27+row,t]+=(col(color)-paper[27+row,t])*a
width=typeset('NAGI',107,43,30,'122541',.31,.215,.152,False)
typeset('WINDBEND',107+width+30,43,30,'008892',.31,.215,.15,False)
typeset('RIDER   /   02',1477,46,13,'395971',.37,0,.142)
for name,ang,elev,cx,w,scale in [('FRONT',0,1,154,300,255),('PROFILE',90,1,581,554,255),('REAR',180,1,1008,292,255),('THREE QUARTERS',41,13,1370,454,224)]:
 render_cell(name.replace(' ',''),ang,elev,cx,292,w,414,max(w,414)/scale,(0,.014,1.024))
 typeset(name,cx,510,11.5,'395671',.384)
rig.data.pose_position='POSE'
choices=[('wait',18,42,7),('lean',26,206,16),('air',5,78,9),('stunt',14,75,4),('fall',47,-4,73),('cheer',15,9,6)]
for i,(name,f,a,e) in enumerate(choices):
 x,y=267+533*(i%3),696+333*(i//3)
 w,h=508,270
 span,target=framing(name,f,a,e,w,h,1.058)
 render_cell(name,a,e,x,y,w,h,span,target)
 typeset(name.upper(),x,y+156,12,'00848d',.346)
savepng('out/sheet.png',np.rint(paper))
