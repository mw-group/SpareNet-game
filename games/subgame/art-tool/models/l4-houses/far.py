from proof import *
A=Image.open('tmp/paint.png')
rgb=np.array(A)
coords=json.load(open('tmp/trims.json'))
def add(name,x,y,img):
 w,h=img.size
 A.paste(Image.fromarray(np.pad(np.array(img),((5,5),(5,5),(0,0)),mode='edge')),(x-5,y-5))
 coords[name]=[x,y,w,h]
for j in range(2):
 name='house-'+'ab'[j]
 p,n,u,f,m=mesh=data(name)
 for i in range(3):
  w=[2.80+j*.70,2.39+.3*j,2.80+.70*j][i]
  top=4.56 if i==1 else 6.52+j*.5
  sel=~(np.isin(m,['snow','snowblue','lip','shadelip','shingle'])&(p[f][:,:,2].mean(1)>4.1))
  if i==1:sel&=(p[f][:,:,0].max(1)<2.95+j*.70)
  if i!=1:sel&=np.abs(p[f][:,:,0].mean(1))<w
  img=raster(mesh,rgb,270 if i==1 and j else 90*i,0,(73,88),bg=(81,44,34),box=(-w,-1.005,w,top),exclude=sel,aa=4)
  add('f'+str(j)+str(i),5+83*(j*3+i),731,img)
mesh=data('station');p,n,u,f,m=mesh
for i in range(4):
 w=4.53 if i%2==0 else 4.03
 img=raster(mesh,rgb,i*90,0,(74,83),bg=(77,42,35),box=(-w,-1.005,w,11.815),aa=4)
 add('fs'+str(i),5+i*84,829,img)
for i,t in enumerate(['snow','snowblue','lip','stone','log','wood','metal','ruby','car','cream','dark','shingle']):
 x,y,w,h=coords[t]
 add('f'+t,5+i%6*59,922+i//6*52,A.crop((x,y,x+w,y+h)).resize((49,40),Image.Resampling.LANCZOS))
im=A.crop((580,8,848,192)).resize((47,70));im.paste(A.crop((365,912,491,1019)).resize((38,31)),(5,13));add("foven",341,829,im)
im=A.crop((533,399,739,476)).resize((92,38));add("frail",398,829,im)
im=A.crop((511,730,760,802)).resize((92,24));add("fledge",398,878,im)
# Narrow leg trim carries the masonry foot and shoe even in the 80-triangle mesh.
x,y,w,h=coords['fshingle']
leg=A.crop((589,206,873,241)).rotate(90,expand=True).resize((w,h))
leg.paste(A.crop((928,422,1019,530)).resize((w,7)),(0,h-7))
leg.paste(A.crop((511,733,700,797)).resize((w,1)),(0,h-8))
leg.paste(A.crop((613,640,745,715)).resize((w,2)),(0,h-10))
leg.paste(A.crop((779,821,900,840)).resize((w,1)),(0,h-21))
del coords['fshingle']
add('fleg',x,y,leg)
# A low-resolution painted truss in shade, seen through the near timberwork
x,y,w,h=coords['fcream']
post=raster(data('mast'),rgb,0,0,(w,h),bg=(72,42,31),box=(-1.05,6.2,1.05,9.13),aa=3)
del coords['fcream']
add('fpost',x,y,post)
# Project the complete window sill trim onto the simplified carriage side
name='cabin'
side=raster(data(name),rgb,90,0,(49,40),box=(-1.188,-3.63,1.188,-2.503),aa=3)
add('fcar',*coords['fcar'][:2],side)
A.save('tmp/atlas.jpg',quality=96,subsampling=0,optimize=True)
json.dump(coords,open('tmp/far.json','w'))
