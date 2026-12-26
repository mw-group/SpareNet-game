"""The curve represents the cord centre line. Reference bob extends 248 mm
from its knot. The strike datum on a cast is 120 mm from the knot."""
from dance import *
catches={'light1':.66,'light2':.66,'light3':.84,'heavy':1.16,'run-hit':.74,'roll-hit':.54,'fall-hit':.573,'kill':1.37,'backstab':1.32}
def flight(n,t,f):
    a=f.pos('gripR')
    catch=catches[n]
    start={'light1':.043,'light2':.115,'light3':.043,'heavy':.064,'run-hit':.099,'roll-hit':.071,'fall-hit':-.2,'kill':.387,'backstab':.337}[n]
    stiletto=n in ['kill','backstab']
    show=smooth((t-start)/(.114 if stiletto else .036))*smooth((catch-t)/(.108 if stiletto or n=='fall-hit' else .041))
    s=np.linspace(0,1,11)[:,None]
    if show<1e-7:return np.tile(a,(11,1)),-Z,0
    def r(*p):return curve(t,p)
    def orbit(q,d,z):return yaw(q)@Y*d+Z*z
    def under(q,d):return d*(Y*cos(radians(q))-Z*sin(radians(q)))
    skew=None;curl=O;offaxis=None
    if n=='light1':
        ang,rad=r((.043,-81,.13),(.084,-6,.296),(.145,105,.396),(.205,219,.445),(.254,297,.523))
        loop=a+X*.189+under(ang,rad)
        p=r((.22,.615,-.554,1.229),(.269,.596,-.118,1.37),(.31,.495,.636,1.289),(.354,.173,1.401,1.274),(.398,.031,2.645,1.27),(.43,.0,3.3,1.27),(.449,.012,3.20,1.23),(.497,.07,2.368,.826),(.561,.22,1.245,.569),(.633,.315,.628,.794),(.66,.286,.404,.923))
        p=mix(loop,p,smooth((t-.211)/.061))
        curl=r((.05,.019,-.024,.03),(.17,.034,.061,-.013),(.28,.056,-.115,-.069),(.37,.108,.026,-.145),(.43,0,0,0),(.5,.085,0,-.203),(.579,.034,-.018,-.121),(.66,0,0,0))
    elif n=='light2':
        ang,rad,z=r((.115,-29,.769,1.204),(.196,-53,1.041,1.474),(.265,-84,1.65,1.622),(.31,-95,2.36,1.364),(.34,-80,3,1.269),(.42,-10,3,1.269),(.5,60,3,1.269))
        p=orbit(ang,rad,z)
        if t>.5:
            # The sweep runs on around the outside of the hand in a narrowing cone.
            q,rr=r((.5,-.55,2.429),(.537,41,1.195),(.574,137,.626),(.617,251,.407),(.66,359,.151))
            runout=a+rr*(.80*X+under(q,.60))
            p=runout
        curl=yaw(ang)@X*r((.12,.038),(.26,.107),(.34,.15),(.46,.127),(.505,.082),(.558,.033),(.66,0))[0]-Z*.052
    elif n=='light3':
        # Low to rear to zenith, accelerates along the last quadrant.
        p=r((.043,.533,.33,.898),(.101,.61,.297,.404),(.144,.64,-.127,.156),(.203,.682,-.975,.441),(.267,.628,-1.489,1.402),(.318,.535,-1.23,2.469),(.375,.317,-.41,3.312),(.417,.177,.673,3.449),(.454,.079,1.607,3.021),(.504,.005,3.14,1.672),(.53,.0,3.6,1.153),(.562,.013,3.465,.946),(.624,.07,2.944,.845),(.68,.191,2.167,.862),(.772,.508,.737,1.063),(.84,.53,.07,1.204))
        curl=r((.04,.036,0,-.023),(.22,.067,.033,-.13),(.354,.097,-.19,-.064),(.465,.16,-.139,-.209),(.53,0,0,0),(.592,.038,.06,-.142),(.743,.12,0,-.274),(.837,0,0,0))
    elif n=='heavy':
        q,rad,z=r((.072,168,.399,.874),(.1,170,.579,.768),(.157,143,.893,.862),(.23,96,1.045,1.994),(.311,54,1.259,2.244),(.455,-39,1.808,2.315),(.59,-125,2.412,2.235),(.66,-190,2.746,1.96),(.72,-190,3.2,1.283),(.81,-360,3.2,1.283),(.90,-530,3.2,1.283),(.934,-568,2.094,1.165),(.989,-655,.925,1.223))
        p=orbit(q,rad,z)
        if t<.10:
            p+=X*.61*smooth((.10-t)/.028)
        bow=r((.071,.03),(.24,.084),(.52,.201),(.713,.105),(.806,.198),(.91,.132),(.995,.036))[0]
        curl=yaw(q)@(-X*bow)-Z*.082+X*.11*smooth((.19-t)/.05)
        if t>.93:
            # Two progressively closer revolutions around the forearm axis
            axis=unit(f.pos('handR')-f.pos('foreR'))
            plane=axes(axis,Z)
            phase=(t-.952)*360*2/.208
            radius=r((.935,1.19),(.995,.467),(1.051,.301),(1.116,.163),(1.16,.041))[0]
            radial=plane@v(0,cos(radians(phase)),sin(radians(phase)))
            ring=a+radius*radial+axis*(.12*smooth((1.16-t)/.11))
            k=smooth((t-.93)/.056)
            p=mix(p,ring,k)
            curl=mix(curl,plane@v(0,sin(radians(phase)),-cos(radians(phase)))*radius*.41,k)
    elif n=='run-hit':
        p=r((.096,.537,-.464,.942),(.178,.751,-.808,.851),(.24,1.052,-.937,1.178),(.295,1.396,-.139,1.327),(.328,1.123,1.133,1.28),(.365,.464,2.823,1.252),(.39,0,3.5,1.234),(.432,-.166,3.226,1.098),(.501,-.319,2.348,.768),(.58,-.103,1.568,.649),(.672,.344,.891,.919),(.721,.423,.581,1.051),(.74,.382,.455,1.065))
        curl=r((.099,.034,-.027,-.051),(.222,.073,-.109,-.057),(.311,.154,-.159,-.126),(.39,0,0,0),(.546,-.11,.104,-.184),(.741,.019,.025,-.039))
    elif n=='roll-hit':
        q,rad,z=r((.071,64,.659,.379),(.149,113,1.023,.436),(.203,102,1.937,.324),(.24,70,2.90,.268),(.30,5,2.90,.268),(.36,-60,2.90,.268),(.389,-77,2.105,.267),(.426,-51,1.402,.426),(.48,-29,.966,.573),(.54,20,.522,.84))
        p=orbit(q,rad,z)
        curl=yaw(q)@(-X*.12)-.051*Z
    elif n=='fall-hit':
        end=r((0,.053,.4,.436),(.02,.027,.4,.321),(.04,.006,.4,.047),(.05,0,.4,.001),(.09,.001,.4,.006),(.17,.027,.441,.012),(.259,.056,.551,.056),(.339,.125,.548,.033),(.435,.227,.531,.066),(.554,.374,.421,.434),(.573,.39,.423,.477))
        offaxis=unit(end-a)
        p=end-.128*offaxis
        curl=v(.027,.024,.013)*smooth((t-.05)/.063)
    else:
        u=t+(.05 if n=='backstab' else 0)
        aim=v(0,1.,1.2) if n=='backstab' else v(0,1.1,1.)
        gripDir=-(f.rot('gripR')@rest['gripR'][1][:,0])
        p=a+.240*gripDir
        if u>1.05:
            q=unit(v(0,.436,-1))
            p=mix(aim-.128*q,curve(u,[(1.07,*(aim-.128*q)),(1.166,.004,aim[1]-.046,aim[2]+.088),(1.251,.186,.71,aim[2]+.013),(1.313,.45,.378,.925),(1.374,.536,.261,.898)]),smooth((u-1.05)/.06))
            offaxis=unit(mix(q,unit(p-a),smooth((u-1.08)/.16)))
            curl=v(.057,.004,-.064)*smooth((u-1.09)/.117)
        else:offaxis=gripDir
    direction=unit(p-a) if offaxis is None else offaxis
    # During a catch reduce both the length and the visible mass. Interpolate
    # the ten rings, using the hammer's suspension point for the last one.
    b=p-.12*direction
    if (b-a)@direction<.028 and offaxis is None:
        b=a+.028*direction
    if n=='fall-hit' and (b-a)@direction<.035:b=a+.035*direction
    d=(b-a)*show
    if norm(d)>2.993:d=unit(d)*2.993
    bow=(curl-unit(d)*(unit(d)@curl))*min(1,norm(d)*1.86)*show
    bow*=min(1,sqrt(max(0.,3**2-d@d))/max(.00001,2*norm(bow)))
    out=a+s*d+4*s*(1-s)*bow
    if n=='heavy' and t>.896:
        axis=unit(f.pos('handR')-f.pos('foreR'))
        # As the fist reels in, the bend travels down the cord. Lead with
        # the wrist and bring the ten links round it in sequence.
        turn=smooth((t-.896)/.052)
        winding=a+s**2*d+(s*(1-s)**1.37)*norm(d)*axis*1.12
        out=mix(out,winding,turn)
    return out,direction,show
