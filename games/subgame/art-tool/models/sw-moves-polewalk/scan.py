from controls import *
for n in sys.argv[1:] or dur:
 fs=[control(n,t) for t in np.arange(0,dur[n],.2)]
 print(n,max((round(angle((f.rot(p).T@f.rot(k)).T@g.rot(p).T@g.rot(k)),1),k,round(i*.2,2)) for i,(f,g) in enumerate(zip(fs,fs[5:])) for k,(p,*_) in bones.items() if p and k in f.d),'wrist', [round(max(degrees(acos(np.clip(direction(f,'fore'+k)@direction(f,'hand'+k),-1,1))) for f in fs)) for k in 'LR'],'errors', {k:round(1000*float(max(f.errors[k] for f in fs)),2) for k in fs[0].errors}, 'bends', [round(a(f.angles['arm'+k] for f in fs),1) for k in 'LR' for a in (min,max)])
