from test import *
m,img=base()
poses=[(challenge(n),a,6,v(0,y,h),size,n=='dry') for n,a,y,h,size in zip(stress,[59,79,24,64,74,-45],[-.19,.64,0,.3,.23,.15],[.98,.54,1.14,.71,.87,.51],[163,102,144,176,176,186])]
poses+=[(writing(t),a,19,v(0,.19,.54),220,True) for t,a in [(14,35),(68,-69)]]
examine(m,img,poses,'range')
