# Smooth running on a hero's test page: moves at every picture instead of once per frame,
# on real screen pixels, and the upper body rises and sinks 2 pixels instead of 4.
import sys
src,dst=sys.argv[1:3]
s=open(src,encoding='utf8').read()
R=[('aim=crouch?0:ay*(ax?45:90)','aim=crouch?0:ay*(ax||move?45:90)'),('playerX+=move*velocity*(dt-walkDt+after-before);','playerX+=move*velocity*dt;'),
('const px=Math.round(playerX),py=302-elevation;','const px=Math.round(playerX*3)/3,py=302-elevation;'),
('<canvas id="stage" width="640" height="360"','<canvas id="stage" width="1920" height="1080"'),
('const c=screenCtx;c.drawImage(images.pier','const c=screenCtx;c.setTransform(3,0,0,3,0,0);c.drawImage(images.pier'),
(',y=f.hip[1]-v.hip[1];\n blit(pen,\'legs\'',",y=(legs==='run'?({94:93,93:92,90:91})[f.hip[1]]||f.hip[1]:f.hip[1])-v.hip[1];\n blit(pen,'legs'"),
('elevation=Math.round(double>=0?jumpStart*(1-flip)+4*91*flip*(1-flip):4*82*t*(1-t));','elevation=Math.round(3*(double>=0?jumpStart*(1-flip)+4*91*flip*(1-flip):4*82*t*(1-t)))/3;')]
for a,b in R:
    assert s.count(a)==1,a
    s=s.replace(a,b)
open(dst,'w',encoding='utf8').write(s)
