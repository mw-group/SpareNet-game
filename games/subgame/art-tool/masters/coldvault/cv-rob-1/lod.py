from PIL import Image
for k in ('base','normal','orm'):
 dst=Image.new('RGB',(1024,1024))
 for m,h,y in [(0,763,261),(1,261,0)]:
  src=Image.open(f'tmp/{m}-{k}.jpg')
  dst.paste(src.resize((1024,h),Image.Resampling.LANCZOS),(0,y))
 dst.save('tmp/far-'+k+'.jpg',quality=95,subsampling=0)
