"""Redistribute chart area towards the camera side and the front of the comb.
Curves specify the UV break positions and the slope of each interval.
Slopes apply equally to the master and both game meshes.
"""
import numpy as np
def warp(v,edges,rates):
 return rates[0]*v+sum((b-a)*np.maximum(v-t,0) for t,a,b in zip(edges,rates,rates[1:]))
def remap(parts,densities):
 for name,part in parts.items():
  for i,(p,uv,k) in enumerate(part['fs']):
   if not k.endswith('_wrap') and k!='jacket_out':continue
   X=np.array(uv,dtype=float)
   x,y=X.T
   if name=='receiver':
    # keep the top and left of the breech, economize under the trigger unit
    y=warp(y,[29,88,124],[.91,1.08,.46,.59])
   elif name=='stock':
    x=warp(x,[-170,-144,-131,-98],[.55,1.22,2.67,2.78,2.70])
    y=warp(y,[57,144,197],[1.38,.48,.66,.41])
   elif name=='comb':
    x=warp(x,[-234,-173],[.64,1.13,1.50])
    y=warp(y,[79,127],[1.4,.43,.84])
   elif name=='magazine':y=warp(y,[30,140],[.6,1.48,.55])
   elif name=='grip':y=warp(y,[29,82],[.88,1.91,.62])
   elif name=='barrel':
    x=warp(x,[258,438],[.35,1.25,.4])
   elif name=='jacket':
    y=warp(y,[61],[.99,.60])
   elif name=='fore':
    y=warp(y,[4,41,45,50,65,88],[.8,.28,1.43,3.58,1.39,.78,.73])
   elif name=='rib':y=warp(y,[18.5,34.6],[1.37,.34,.9])
   else:continue
   part['fs'][i]=(p,np.column_stack([x,y]),k)
 for key,val in list(densities.items()):
  n=key.split('_')[0]
  if n=='chassis':
   densities[key]={'side1':3.5,'side-1':5.98,'bow':5.6,'belly':5.65,'mouth':2.8,'mouthbase':2,'lip':4.6}[key[8:]]
  if key=='jacket_in':densities[key]=2.5
  if key.startswith('jacket_vent'):densities[key]=5.7
  if key in ('race_wrap0','saddle_wrap0','safety-1_wrap0','safety-1_wrap-1','handle_wrap0'):densities[key]=6.25
  if key=='receiver_end0':densities[key]=6.5
  if key=='receiver_end-1':densities[key]=3.25
  if key=='receiver_windowFalse':densities[key]=6.3
  if key=='receiver_windowTrue':densities[key]=3.0
  if key=='receiver_windowTruebase':densities[key]=2.7
  if n=='comb' and key=='comb_wrap-1':densities[key]=5.85
  if n.startswith('pin') and key.endswith(('-1','0')):densities[key]=5.7
  if n=='trigger':densities[key]=5.6
  if n.startswith('wind') and 'wrap' in key and key[-1]!='p':densities[key]=5.65
