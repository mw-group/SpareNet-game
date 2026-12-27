from review import *
from garment import *
m=create()
tex=np.array(Image.open('paint.jpg').convert('RGB'),float)
sheet=Image.new('RGB',(1600,1400))
for i,(r,t) in enumerate([(21,10),(-142,33),(-22,32),(42,63)]):
 w,h=(1600,500) if i<2 else (800,400)
 sheet.paste(raster(m.V,m.F,m.uv,tex,r,t,w,h,[191,22,144,210][i]),(0 if i<3 else 800,min(i*500,1000)))
sheet.save('tmp/focus.png')
