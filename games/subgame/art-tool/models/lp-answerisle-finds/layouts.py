angles={
'd-clam':[(21,43),(-158,53)],'d-crab':[(14,31),(-133,42)],
'd-curio':[(38,38),(-118,28)],'d-glass':[(-28,33),(142,53)],
'd-kelp':[(-20,52),(150,33)],'d-rope':[(-14,35),(148,28)],
'd-stone':[(-18,36),(145,29)],'d-wood':[(-22,37),(161,48)],
'pebble':[(-26,37),(152,50)],'rock':[(9,32),(-152,45)],
'stump':[(-24,36),(148,40)],'rod':[(49,21),(-99,15)],
'mud0':[(-13,48),(136,34)],'mud1':[(-12,33),(145,40)],
'can':[(54,27),(-112,37)],'oranges':[(-11,31),(145,29)]}
def backdrop(W,H):
 # Soft ivory and seafoam grounds, echoing the figure turnaround.
 for i,clr in enumerate([(.958,.932,.868),(.782,.892,.817)]):
  y=-i*H/2
  mat=emission('ground',clr)
  obj('ground',[(0,y,-1000),(0,y-H/2,-1000),(W,y-H/2,-1000),(W,y,-1000)],[[0,1,2,3]],mat)
def rule(x,y,w,g):
 for side in [-1,1]:
  u=x+side*g
  obj('line',[(u,y,-450),(u+side*w,y,-450),(u+side*w,y-1.1,-450),(u,y-1.1,-450)],[[0,1,2,3]],rule_mat)
