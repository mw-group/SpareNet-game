"""Unlit projection check for an approximately 6 m chase camera, 48 degrees FOV."""
from posed import *
m=painted(True)
W=1560;H=1000
sheet=Image.new('RGB',(W,H),'#f8e6de')
for j,name in enumerate(m.frames):
    f=m.frames[name]
    for i in range(2):
        tip=pose(m,name,int(f*[.29,.66][i]))
        pic=draw(m,tip,ang=164 if i==0 else -145,up=33,width=220,height=165,zoom=.115,tint=[(245,34,46),(23,148,152)][i],ss=2)
        sheet.paste(pic,((j%7)*220,(j//7*2+i)*165),pic)
sheet.save('tmp/field.png')
