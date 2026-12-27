from check import *
for n in budgets:
 a,_=load(Path('out/sw-'+n+'.glb')); b,_=load(Path('out/sw-'+n+'-far.glb'))
 print(n, [min((overlap(a,b,az,el),az) for az in range(0,181,15)) for el in (0,3,6,15,30,45,60)])
