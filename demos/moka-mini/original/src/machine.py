collect('01    MOKA-MINI    /    Cabinet')
rig=root('MOKA-MINI')
# Curved foot, cast shell and fluted brew recess
for x in (-1.14,1.14):
    for y in (-.89,.88):
        cyl('Rubber foot',(x,y,.105),.226,.20,shadow,.052,rig)
        tor('Foot collar',(x,y,.15),.205,.022,brass,rig)
molded('Deep green sole',(0,-.105,.2),(3.14,2.88,.179),.5,.079,teal,rig)
molded('Butter piping',(0,-.105,.266),(3.22,2.92,.08),.5,.035,vanilla,rig)
molded('Cast base',(0,-.105,.372),(3.25,2.96,.213),.51,.102,mint,rig)
molded('Drip tray rim',(0,-.72,.48),(2.79,1.54,.084),.38,.038,brass,rig)
molded('Drip tray',(0,-.72,.518),(2.695,1.44,.057),.34,.026,silver,rig,.003)
for i in range(-6,7):
    x=.188*i
    molded('Tray slot',(x,-.737,.545),(.076,1.07-.21*(abs(i)/6)**4,.018),.037,.007,forest,rig,.0008)
molded('Backbone',(0,.664,1.639),(3.08,1.41,2.71),.424,.197,mint,rig)
molded('Fluted backsplash',(0,-.029,1.532),(2.65,2.133,.185),.23,.085,teal,rig,.007,face)
for i in range(-10,11):
    x=i*.117
    box('Bakelite flute',(x,-.124,1.47),(.082,.068,1.715-.05*(i/10)**8),.033,teal if i%2 else teal,rig)
for s in [-1,1]:
    for j in range(5):
        box('Vent',(s*1.539,.37+.141*j,1.59),(.032,.066,.834),.015,teal,rig)
    box('Side rail',(1.525*s,.68,.795),(.043,.793,.052),.018,vanilla,rig)
molded('Lower head',(0,.127,2.437),(3.08,2.425,.269),.448,.105,teal,rig)
molded('Lower welt',(0,.127,2.532),(3.239,2.568,.135),.502,.054,vanilla,rig)
molded('Mint housing',(0,.127,3.232),(3.31,2.63,1.445),.527,.209,mint,rig,.009)
molded('Gasket',(0,.127,3.835),(3.302,2.632,.056),.541,.025,teal,rig,.004)
molded('Cream pinstripe',(0,.127,3.875),(3.309,2.637,.074),.532,.032,vanilla,rig,.004)
molded('Pillowed cap',(0,.127,3.966),(3.287,2.619,.258),.527,.124,mint,rig)
# Inlaid rounded logotype
lettering('MOKA-MINI',(0,-1.204,3.648),2.02,forest,rig,be=.006,th=.016,space=1.1)
lettering('MOKA-MINI',(-.005,-1.225,3.665),2.021,vanilla,rig,be=.006,th=.013,space=1.1)
collect('02    Instruments    /    Heat, pressure and switch')
GZ=3.034
for title,y,r,h,mat,b in [('Socket',-1.194,.487,.102,teal,.043),('Instrument',-1.234,.457,.103,gold,.038),('Bezel',-1.299,.397,.063,brass,.024),('Enamel dial',-1.326,.383,.03,vanilla,.012)]:
    disk(title,(0,y,GZ),r,h,mat,b,rig)
tor('Rolled bezel',(0,-1.318,GZ),.408,.027,gold,rig,face)
for tg in [(-116,-40,teal),(-36,66,ochre),(70,116,red)]:
    arc('Pressure zones',(0,-1.348,GZ),.316,tg[0],tg[1],.018,tg[2],rig)
for i in range(-10,11):
    a=rad(11.3*i);r=.254 if i%2==0 else .269
    box('Scale',(r*sin(a),-1.351,GZ+r*cos(a)),(.021 if i%2==0 else .012,.011,.067 if i%2==0 else .039),.005,forest,rig,(0,a,0))
for s in (-1,1):
    ball('Bean insignia',(s*.031,-1.353,GZ-.188-s*.015),(.026,.012,.061),cocoa,rig,(0,.48,0),20)
needle=root('Needle pivot',(0,-1.378,GZ),rig)
curve('Vermilion pointer',[(0,0,-.108),(0,0,.02),(0,0,.294)],.028,red,needle,[1.3,.77,.26])
disk('Axle',(0,-1.404,GZ),.059,.034,forest,.012,rig)
disk('Axle rivet',(0,-1.427,GZ),.024,.022,gold,.009,rig)
# Ribbed, chamfered selector
X=.955
for y,r,h,m in [(-1.199,.347,.07,teal),(-1.238,.301,.066,gold),(-1.252,.26,.083,darkred)]:
    disk('Selector',(X,y,GZ),r,h,m,.027,rig)
for i in range(-4,5):
    a=rad(31*i)
    box('Index',(X+.389*sin(a),-1.207,GZ+.389*cos(a)),(.026,.027,.072 if i%2==0 else .04),.012,vanilla,rig,(0,a,0))
knob=root('Brew selector',(X,-1.297,GZ),rig)
disk('Terracotta knob',(0,-.079,0),.231,.24,terra,.067,knob)
for a in uv(24):
    ball('Grip',(.222*sin(a),-.063,.222*cos(a)),(.023,.075,.022),terra,knob,N=16)
disk('Thumb grip',(0,-.198,0),.159,.032,red,.015,knob)
box('Pointer',(0,-.218,.128),(.043,.03,.144),.014,vanilla,knob)
# Switch and pilot
for y,r,h,m in [(-1.20,.265,.08,teal),(-1.252,.222,.083,gold),(-1.301,.155,.068,shadow)]:
    disk('Toggle frame',(-X,y,2.936),r,h,m,.03,rig)
toggle=root('Snap toggle',(-X,-1.332,2.94),rig)
disk('Switch', (0,-.146,0),.057,.34,silver,.025,toggle)
ball('Switch tip',(0,-.326,0),(.112,.168,.103),red,toggle,N=36,w=.003)
disk('Pilot socket',(-X,-1.217,3.335),.108,.083,brass,.027,rig)
pilot=clay('Pilot | Honey light','F79526',.23,0,.2)
pb=pilot.node_tree.nodes.get('Principled BSDF')
pb.inputs['Emission Color'].default_value=rgb('FFAB21')
ball('Pilot',(-X,-1.26,3.335),(.083,.064,.083),pilot,rig)
for s in (-1,1):
    for z in [2.703,3.666]:
        disk('Panhead',(s*1.285,-1.156,z),.05,.032,gold,.014,rig)
        box('Slot',(s*1.285,-1.176,z),(.066,.01,.01),.004,brass,rig,(0,s*.45,0))
# Feed bowl with fitted loose lid
collect('03    Hopper    /    Beech lid')
Y=.17
lathe('Hopper',(0,Y,4.057),[(.61,0),(.666,.03),(.67,.11),(.699,.18),(.792,.332),(.816,.375),(.79,.4),(.721,.404),(.68,.37),(.617,.241),(.565,.137),(.498,.105),(.002,.105)],vanilla,rig,N=80,rough=.009)
tor('Bowl trim',(0,Y,4.443),.774,.042,ochre,rig,w=.005)
tor('Hopper seal',(0,Y,4.136),.664,.038,brass,rig)
lid=root('Hopper lid',(0,Y,4.48),rig)
lathe('Turned wood lid',(0,0,0),[(.694,-.065),(.796,-.024),(.846,.008),(.842,.059),(.804,.089),(.702,.1),(.48,.121),(.20,.128),(.001,.13)],terra,lid,N=80,rough=.007)
tor('Rim',(0,0,.076),.804,.014,latte,lid)
cyl('Brass collar',(0,0,.124),.151,.058,gold,.027,lid)
ball('Beech knob',(0,0,.209),(.154,.15,.121),nut,lid,N=36,w=.004)
# Group head, filter and wand
collect('04    Brewing    /    Filter and steam wand')
BY=-.774
for r,z,h,m in [(.524,2.345,.155,brass),(.473,2.249,.124,silver),(.455,2.165,.075,shadow),(.458,2.125,.088,gold),(.379,2.057,.108,brass),(.175,1.999,.085,silver),(.119,1.936,.116,gold)]:
    cyl('Group head',(0,BY,z),r,h,m,min(h*.38,.038),rig)
tor('Spout lip',(0,BY,1.897),.105,.018,brass,rig)
cyl('Spout interior',(0,BY,1.879),.083,.011,shadow,.003,rig)
arm=root('Portafilter',(0,BY,2.135),rig,(0,rad(3),rad(-24)))
for x,r,h,m in [(.557,.096,.452,brass),(.843,.121,.43,silver),(1,.153,.18,gold)]:
    cyl('Handle ferrule',(x,0,0),r,h,m,.035,arm,(0,pi/2,0))
lathe('Walnut lever',(1,0,0),[(.1,0),(.13,.05),(.151,.145),(.164,.27),(.19,.59),(.207,.85),(.202,.958),(.18,1.026),(.139,1.068),(.087,1.084),(.001,1.091)],nut,arm,(0,pi/2,0),56,.007)
for x in [1.141,1.858,1.908]:
    tor('Lathe line',(x,0,0),.153 if x<1.6 else .206,.012,latte if x<1.6 else cocoa,arm,(0,pi/2,0))
cyl('Handle pin',(2.093,0,0),.069,.018,gold,.008,arm,(0,pi/2,0))
ball('Ball joint',(-1.01,-.607,2.316),(.183,.16,.163),brass,rig)
curve('Steam wand',[(-1.01,-.607,2.33),(-1.045,-.601,2.12),(-1.31,-.705,1.874),(-1.39,-.825,1.73),(-1.393,-.842,1.506),(-1.283,-.95,1.079)],.057,silver,rig)
cyl('Insulated sleeve',(-1.384,-.844,1.635),.1,.286,teal,.041,rig,(-.15,-.047,0))
cyl('Steam tip',(-1.293,-.943,1.096),.092,.213,brass,.021,rig,(-.232,-.232,0))
for f in range(288):
    a=at(f,(102,-.73),(105,-.89),(107,.71),(109,.54),(111,.58))
    key(toggle,f,rotation_euler=(-a,0,0))
    key(knob,f,rotation_euler=(0,rad(at(f,(110,-63),(112,-78),(116,-5),(118,-8),(122,65),(124,57),(127,61))),0))
    angle=at(f,(112,-105),(117,-66),(119,-72),(126,58),(128,28),(131,42),(176,47),(181,12),(188,-41),(198,-32),(250,-58),(287,-63))
    key(needle,f,rotation_euler=(0,rad(angle+(sin(2.4*f)*2.5+cos(f*1.3))*ramp(f,121,126)*(1-ramp(f,175,189))),0))
    key(pb.inputs['Emission Strength'],f,default_value=at(f,(106,0),(107,4.6),(109,1.2),(111,3.6),(180,3.6),(186,1.6)))
    z=at(f,(60,3.5),(65,0),(67,.2),(69,0),(70,.044),(71,0))
    key(lid,f,location=(0,Y,4.479+z),rotation_euler=(.022*z,.13*z+.054*sin(f*2.6)*ramp(f,60,65)*(1-ramp(f,67,71)),0))

