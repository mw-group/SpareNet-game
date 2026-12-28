def ease(a,b,t):
 r=np.clip((t-a)/(b-a),0,1);return r*r*(3-2*r)
X,Y,Z=xyz.T*1000
U=np.abs(X)
for s in [-1,1]:
 su=side(s)
 arm=(mark('paw')&(s*X>0))*1.
 thumb=arm*(ease(-50,-117,Y)*ease(283,345,Z)*ease(305,345,U))
 forearm=arm*ease(238,310,U)*ease(461,387,U)
 xyz[:,0]+=s*(.014*forearm+.006*thumb+.012*arm*ease(360,420,U))
 xyz[:,1]+=.009*thumb+.008*forearm*ease(-13,-66,Y)
 xyz[:,2]-=.011*thumb
 # spread stance
 ft=mark('foot')&(s*X>0)
 xyz[:,0]+=s*ft*ease(178,72,Z)*(.018+.023*ease(210,18,U))
 xyz[:,1]+=ft*.014*ease(-115,-205,Y)
# sculpt a broader contact area where paw attaches
relax(xyz,mark('paw')*.17,2)
