from layout import *
def panels():
 rows=[]
 y=0
 for n in ['wall-long','wall-end','rock-c','bridge','pier','gate']:
  h=148 if n!='gate' else 280
  for i,a in enumerate([angles(n)[0],(88,6) if n in ('bridge','pier') else angles(n)[1]]):
   for j,k in enumerate([n,n+'-far']):
    rows.append((k,640*j,y,640,h,[a]))
   y+=h
 return 1280,y,rows
