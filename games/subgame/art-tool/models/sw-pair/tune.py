from check import *
for p in [Figure(True),Figure(False)]:
 for n in ['hangs','hangs-talk','stand']:
    for t in [0,21,43,63,115,151]:
        f=pose(p,n,t)
        k='L' if p.L else 'R'
        print(p.name,n,t,'error',round(1000*float(max(f.errors.values())),1),'wrist tilt',round(float(angle(f.rot('fore'+k).T@f.rot('hand'+k))),1))
        if not t or (n=='hangs-talk' and t==43):
            for key in ['hips','armR','foreR','handR','armL','foreL','handL']:
                print(key,np.round(f.pos(key)*p.scale,3))
