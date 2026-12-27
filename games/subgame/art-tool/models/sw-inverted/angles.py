from sheet import *
for w in range(8):
    d=ry(-w*45)@Z
    picture((w%4*400,w//4*581,400,581),'clings',36,d,-Y,171)
for j,d in enumerate([.65*X-Y,-X-.45*Y,-X+.57*Y,X+.36*Y]):
    picture((400*j,1162,400,570),'clasps',0,d,Z,140,post=True)
page.crop((0,0,1600,1732)).save('tmp/angles.png')
