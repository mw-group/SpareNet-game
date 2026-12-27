# Under the raised arm, let some weight rest on the breast rather than
# turning the inside of the sleeve with the arm through the load pad.
def ease_arm(m):
    for v,t in [(1059,.023),(1060,.058),(1061,.041),(1062,.026),(1063,.012),
                (1064,.017),(1076,.022),(1077,.014),(1072,.027),(1073,.023),
                (1128,.021),(1129,.037),(1140,.029),(1141,.018),
                (1091,.034),(1092,.022),(1080,.019),(1103,.021),
                (989,.037),(990,.067),(991,.035),(1001,.051),(1002,.039),(1013,.023)]:
        b=rig.index('armL' if v>=1058 else 'armR')
        m.W[v,b]-=t;m.W[v,3]+=t
    relax(m,D)
ease_arm(parts[1])
