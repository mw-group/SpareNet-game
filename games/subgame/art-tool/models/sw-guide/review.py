"""Compact contact prints of Cycles batches for visual review."""
from PIL import Image,ImageOps
import sys
def contact(names,out,w=475,h=648,n=3,color='#69625e',cover=False):
    im=Image.new('RGB',(n*w,((len(names)+n-1)//n)*h),color)
    for i,name in enumerate(names):
        src=Image.open(name if '/' in name else 'tmp/'+name+'.png').convert('RGBA')
        panel=(ImageOps.fit if cover else ImageOps.contain)(src,(w,h),Image.Resampling.LANCZOS)
        im.paste(panel,(w*(i%n)+(w-panel.width)//2,h*(i//n)+(h-panel.height)//2),panel)
    im.save('tmp/'+out+'.jpg',quality=95)
if __name__=='__main__':
    j=sys.argv[1]
    contact(['refs/guide-face.jpg','low','front','quarter','side','shut'],'pf'+j,535,682,3,cover=True)
    contact(['refs/guide-figure.jpg','watch','back','right','gift','ground','rest','quarter'],'pg'+j,448,510,4)
    if len(sys.argv)>2:
        contact(['here','turn','left','far','farSide','d2','d10','d30'],'details'+j,432,475,4)
        contact(['hold','reach','offer','cradle','cord','toes'],'hands'+j,500,372,3)
        contact([n+str(i) for n in ['close','near','wide','walk'] for i in range(5)],'verify'+j,374,426,5)
