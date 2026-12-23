import math
ORDER=['wall-long','wall-low','wall-end','pillar','stub','plinth','menhir','rock-a','rock-b','rock-c','fence','sign','bridge','pier','gate','wall-long-far','wall-end-far','rock-c-far','bridge-far','pier-far','gate-far']
def base(name):return name.replace('-far','')
def floor(name):return -.42 if base(name) in ('bridge','pier') else 0.
def angles(name):
 b=base(name)
 if b in ['bridge','pier']:return [(58,22),(-129,31)]
 if b=='gate':return [(8,8),(165,15)]
 if b=='sign':return [(-10,7),(151,13)]
 if b=='wall-end':return [(22,10),(-144,16)]
 if b in ('rock-c','rock-a','rock-b','plinth'):return [(22,28),(-133,33)]
 if b in ('pillar','menhir'):return [(12,10),(-137,17)]
 return [(-22,13),(147,20)]
def layout(names,review=False):
 rows=[];y=0;names=[n for n in ORDER if n in names]
 if review:
  for n in names:
   if n.endswith('-far'):continue
   h=388 if n=='gate' else 288
   rows.append((n,0,y,1600,h,[(0,4),(90,5),(180,8),(-90,8),angles(n)[0],angles(n)[1]]))
   y+=h
 else:
  y=48
  for pair,h in [(['wall-long','wall-low'],313),(['wall-end','pillar','stub'],386),(['plinth','menhir'],324),(['rock-a','rock-b','rock-c'],264),(['fence','sign'],290),(['bridge'],316),(['pier'],318),(['gate'],379),(['wall-long-far','wall-end-far','rock-c-far'],248),(['bridge-far','pier-far'],248),(['gate-far'],368)]:
   if not any(n in names for n in pair):continue
   for j,n in enumerate(pair):
    if n in names:rows.append((n,j*1600//len(pair),y,1600//len(pair),h,angles(n)))
   y+=h
 return 1600,y,rows
