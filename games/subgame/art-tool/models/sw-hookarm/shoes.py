"""Sewn boots. Width from the last, fore-aft position, and height.
Positive angles go around the outside of each foot. Preserve the two
planted pivots exactly at y=69 and -226 in Blender space.
"""
from math import pi,sin,cos,copysign

last=[
    # transition from the ankle wraps onto the tongue
    [(0,-105,101),(27,-91,105),(40,-61,111),(43,-20,103),(41,15,102),(27,37,108),(0,46,109)],
    [(0,-167,70),(35,-134,75),(46,-80,84),(43,-26,79),(42,20,78),(34,44,78),(0,52,83)],
    # soft knuckles, tucked heel
    [(0,-221,44),(33,-199,47),(52,-137,52),(46,-66,43),(43,0,46),(39,45,47),(0,66,47)],
    [(0,-232,25),(36,-209,19),(56,-148,19),(49,-66,22),(45,4,19),(39,52,19),(0,69,18)],
    # bevel onto the ground
    [(0,-226,0),(32,-205,0),(52,-148,0),(47,-67,0),(43,3,0),(34,51,0),(0,69,0)]]

def boot(i,j):
    u=(j-2+6)%12-6
    t=u*pi/6
    if i<12:
        x,y,w,f,b,h=[(112,2,57,61,66,416),(111,5,50,56,59,383),
            (109,8,47,48,59,296),(106,3,39,43,47,192),(108,0,47,55,49,147)][i-7]
        roll=sin(2*t+i*2.4)
        r=1+.035*roll+.02*cos(3*t+i)
        return x+w*sin(t)*r,y-(f if cos(t)>0 else b)*cos(t)*r,h+roll*6+sin(t+i)*6
    width,y,h=last[i-12][abs(u)]
    x=108+max(0,-y)*.11+copysign(width,u)
    if i<15:
        h+=sin(t*2+i)*3
        y+=sin(t*3)*3
    return x,y,h
