from check import *
for i in range(4):
 fs=[actions[i](t) for t in np.arange(0,ends[i],.005)]
 print(names[i])
 for k in ('dropL','dropR','L','R'):
  peaks=[(round(j*.005,3),round(f.errors.get(k,0)*1000)) for j,f in enumerate(fs) if f.errors.get(k,0)>.001]
  if peaks:print(k,len(peaks),max(peaks,key=lambda p:p[1],default=None),peaks[::7])
 print('rot',sorted([(round(vv),round(j*.01,3),k) for j,f in enumerate(fs[:-7:2]) for vv,k in turns(f,fs[j*2+7]) if vv>=55],reverse=True)[:8])
 for t in [[.18,.22,.26,.28,.31,.62,.78],[.46,.60,.72],[.44,.92,.94,.96,.98,1.,1.04,1.12,1.2],[.22,.6,.80,.84]][i]:
  f=actions[i](t);Q=mount(f)
  print(t,f.pos('gripR').round(3),(f.pos('gripR')+Q@[v(0,1.3,0),v(0,-.45,0),v(0,1.45,0),v(0,.4,.13)][i]).round(3),*[round(f.angles['arm'+s]) for s in sides])
