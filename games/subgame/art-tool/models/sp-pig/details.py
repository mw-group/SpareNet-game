# Shape the web where the thumb leaves the palm. Spread the mouth interior
# loops enough to keep the cheek and lip edge in the same continuous flow.
hood=[set() for v in P]
for f in F:
    for i in f:hood[i].update(f)
for step in range(2):
    q=P.copy()
    for s in [1,-1]:
        for v in tip_ids[s]:
            P[v]=.56*q[v]+.44*q[list(hood[v])].mean(0)
for j,row in enumerate(M):
    for k,v in enumerate(row):
        h=abs(k-4)/4
        P[mapping[v],2]-=(9+6*h)*(1-j*.25)
