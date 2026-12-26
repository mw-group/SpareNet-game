from puppet import *
for k in clips:
 old=None
 for t in range(clips[k]+1):
    f=pose(k,t)
    a=[round(angle(f.rot(n+'R').T@f.rot(p+'R'))) for n,p in [('arm','fore'),('fore','hand')]]
    if k=='stay' and 48<t<140 and t%4==0:print(k,t,a)
    if old:
     for n in ['armL','armR','foreL','foreR','handL','handR']:
        if angle(old.rot(n).T@f.rot(n))>28:print('speed',n,k,t,angle(old.rot(n).T@f.rot(n)))
    old=f
