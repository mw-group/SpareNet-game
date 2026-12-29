"""Model the expression in the existing continuous facial grid (mm).
The temple, sides, chin seam and ear attachments are fixed.
"""
from math import sqrt
import numpy as np

def sculpt_face(P,W,mapping,data,ga,ramp,blend,side):
 # The rows run through the lower rim, cornea, upper rim and forehead.
 # Straighten out the old diagonal fan and round the orbit in profile.
 for row in range(5,16):
  for col in range(-8,9):
   i=mapping.get(row*40+col%40)
   if i is None:continue
   X,y,z=P[i];x=abs(X);s=side(X)
   a=ramp(x,18,66)*ramp(x,268,189)
   if row in range(7,15):
    height=[891,917,949,980,1016,1044,1076,1110][row-7]
    z+=a*(height-z)
    # Full blink travels 58 mm. Spread it over the iris so the
    # catchlights stay together and lift the centre of the squint.
    lid=[0,.12,.4,.72,1,.51,0,0][row-7]*ramp(x,10,50)*ramp(x,251,195)
    arch=1-ga((x-125)/53)
    lid+=arch*[.08,.15,.15,.13,0,0,0,0][row-7]*ramp(x,20,56)*ramp(x,245,193)
    bw=[0,0,0,0,0,.41,.91,.57][row-7]*ramp(x,24,72)*ramp(x,249,173)
    W[i]={'head':1-lid-bw,'lid'+s:lid,'brow'+s:bw}
   if row==15: W[i]=blend(W[i],'brow'+s,a*.12)
   # Smooth foundation for the dome and a shallow brow shelf.
   if row>=7:
    f=ramp(x,18,62)*ramp(x,270,200)*ramp(row,6,8)*ramp(row,15,13)
    depth=np.interp(z,[880,915,946,981,1015,1041,1076,1110], [284,278,272,263,253,247,234,220])
    rad=np.interp(z,[880,915,946,981,1015,1041,1076,1110],[345,337,324,309,296,285,268,246])
    foundation=7-depth*sqrt(max(.02,1-(x/rad)**2))
    eye=ga((x-128)/69)*ga((z-957)/60)
    y+=f*(foundation-31*eye-10*ga((z-1073)/45)*ga((x-128)/85)-y)
   if row<12:y-=14*ga((x-177)/83)*ga((z-855)/51)*ramp(x,113,154)*ramp(x,283,214)
   P[i]=(X,y,z)
 # Smile. The two pads roll over the incisors and lift at the dimple.
 # Use the same factor on adjacent outer and inner rings so they track
 # together at the corners through the largest mouth-bone rotations.
 for i,(u,v) in data['lips'].items():
  x,y,z=P[i];s=side(x)
  if v==0:
   if z<760:
    P[i,2]-=12*ga(x/65)
    P[i,1]-=26*ga(x/88)
   if 814<z<825:P[i,2]+=9
   if z>856:P[i,2]+=9*ramp(abs(x),40,88)
   if 775<z<795:
    P[i,0]*=1.07
    W[i]=blend(W[i],'head',.22)
   continue
  j=round(v*100)
  d=abs(u-.5)*22
  n=round(d)
  tops=[750,752,762,779,810,833,850,856,851,846,844,848]
  outline=[768,771,779,796,819,838,847,843,834,828,828,832]
  lining=[768,771,779,796,819,837,846,843,834,829,829,833]
  throat=[763,766,775,790,814,834,843,843,839,836,839,842]
  z={20:tops,33:outline,44:lining,90:throat}[j][n]
  mw=[0,.06,.23,.45,.61,.73,.74,.6,.37,.14,0,0][n]*{20:.85,33:1,44:1,90:.57}[j]
  jw=[.82,.82,.82,.83,.74,.38,0,0,0,0,0,0][n]*(1-mw)
  if j in (20,90): jw*=.88
  W[i]={'head':1-mw-jw,'jaw':jw,'mouth'+s:mw}
  if j==20: y+=10*ga(x/57)*(n<4)-9*ga(x/58)*(n>=8)
  if j==33: y+=4*ga(x/60)*(n<4)
  if j==33 and n>=9:y-=7*ga(x/40)
  if j in (20,33,44) and n in (3,4):x*=1.026
  P[i]=(x,y,z)
 # Sculpt the bottom scallop and soften both shoulders of the teeth.
 for i,(u,v) in data['teeth'].items():
  if i in data['lips']:continue
  x,y,z=P[i]
  n=round(abs(u-.5)*14)
  sign=-1 if x<0 else 1
  if v==.09:
   x=[0,7,25,33,37,30,21,0][n]
   z=[824,824,823,821,819,816,816,818][n]
   y-=1
  elif v==.25:
   x=[0,7,28,38,41,40,31,0][n]
   z=[812,812,811,809,808,808,810,811][n]
  elif v==.76:
   x=[0,5,28,38,41,39,32,0][n]
   z=[799,796,795,796,797,798,796,797][n]
  elif v==.9:
   x=[0,7,23,32,36,33,26,0][n]
   z=[795,786,784,786,790,791,790,794][n]
  else:z=791
  if .25<=v<=.9:y-=ga(x/20)
  P[i]=(x*sign,y-1.5,z)
 # Keep the tongue on the floor of the mouth. When it extends the root
 # stays with the jaw, easing under the incisors before the tip curls.
 for i,(u,v) in data['tongue'].items():
  if i in data['lips']:continue
  x,y,z=P[i]
  steps=[.06,.25,.5,.76,.92,1]
  t=np.interp(v,steps,[0,.06,.16,.30,.44,.54])
  y=np.interp(v,steps,[-218,-248,-286,-303,-312,-318])
  z-=np.interp(v,steps,[17,17,14,20,23,24])
  P[i]=(x*.91,y,z+4*ga((v-.51)/.21)*(x/34)**2)
  W[i]={'jaw':.94*(1-t),'head':.06*(1-t),'tongue':t}
