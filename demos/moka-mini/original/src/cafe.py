collect('07    The morning room    /    Sunshine and tiles')
plaster=clay('Butter plaster','FDCB6E',.72,0,.88)
tiles=[clay('Tile | '+a,a,.43,0,.62)for a in ['FFECBD','FFE9BC','FDE1A2','FFEDC2']]
honey=clay('Maple trim','BE6B38',.47,0,.93,True)
maple=clay('Honey maple','ECA861',.57,0,.88)
pine=clay('Pine','FFCB84',.57,0,1.1,True)
peach=clay('Biscuit grout','DAA468',.71,0,.6)
leaf1=clay('Bay leaf','537D4D',.51,0,1,True)
leaf2=clay('Pistachio leaf','92B759',.56,0,1.1,True)
# Countertop, rolled outer edge and pressed fine grain
table=clay('Pale beech table','F4BD79',.58,0,.94,False)
n=table.node_tree.nodes;link=table.node_tree.links.new
tx=n.get('Texture Coordinate');bump=n.get('Bump')
# Fine lengthwise timber striations
for a in n:
    if a.type=='TEX_NOISE' and a.inputs['Scale'].default_value<8:
        v=n.new('ShaderNodeVectorMath');v.operation='MULTIPLY';v.location=(-1250,680);v.inputs[1].default_value=(.15,2.56,.4)
        link(tx.outputs['Object'],v.inputs[0]);link(v.outputs[0],a.inputs[0]);a.inputs['Distortion'].default_value=.35
bump.inputs['Distance'].default_value=.012
box('Pastry counter',(0,-1.3,-.181),(28,13,.36),.08,table)
for j in [-5.62,-3.81,-1.63,.38,2.5,4.32]:
    box('Plank joint',(0,j,.0004),(25,.011,.002),.0,peach)
box('Butter yellow stucco',(0,5.11,5.88),(40,.27,12),.07,plaster)
box('Grout',(0,4.96,1.02),(31,.16,2.11),.032,peach)
for i in range(-12,12):
    for j in range(2):
        x=i*1.01;z=.52+1.012*j
        box('Biscuit tile',(x,4.859+U(-.014,.014),z),(.991,.151,.993),.064,choose(tiles),rot=(0,U(-.01,.01),0))
        if (i+2*j)%4==0:
            for t in range(4):
                a=t*pi/2+.78
                ball('Fleuron',(x+.119*sin(a),4.772,z+.119*cos(a)),(.052,.021,.096),ochre,rot=(0,a,0),N=16)
box('Chair rail',(0,4.825,2.1),(28,.22,.143),.057,honey)
box('Chair rail highlight',(0,4.759,2.173),(28,.157,.058),.025,maple)
# A miniature divided-light window to camera left
sky=clay('Daybreak','BEDFCF',.78,0,0)
sb=sky.node_tree.nodes.get('Principled BSDF');sb.inputs['Emission Color'].default_value=rgb('FFFFE8');sb.inputs['Emission Strength'].default_value=1.2
box('Daybreak',(-7.38,4.79,4.953),(5.071,.22,5.52),.04,sky)
for x in [-9.9,-7.38,-4.86]:
    box('Mullion',(x,4.611,4.87),(.191,.2,5.563),.042,vanilla)
for z in [2.28,4.87,7.55]:
    box('Mullion',(-7.365,4.61,z),(5.25,.23,.18),.05,vanilla)
box('Sill',(-7.4,4.29,2.243),(5.54,.799,.188),.083,vanilla)
for j in range(18):
    x=-9.92+j*.3
    box('Striped cafe blind',(x,4.39,7.674),(.307,.21,3.54),.061,terra if j%2 else vanilla)
    ball('Blind scallop',(x,4.39,5.917),(.154,.099,.172),terra if j%2 else vanilla,N=16)
# Dresser
for x in (4.75,-12.25):
    box('Kitchen shelf',(x,4.39,4.475),(7.13,1.044,.183),.064,honey)
    box('Painted lip',(x,3.907,4.47),(7.12,.106,.066),.022,maple)
    for j in (-1,1):box('Corbel',(x+j*2.62,4.44,4.202),(.153,.734,.164),.052,honey,rot=(rad(35),0,0))
    cyl('Copper rail',(x,4.384,4.055),.041,5.45,brass,.024,rot=(0,pi/2,0))
    for j,t in enumerate([mint,terra,yellow,teal,vanilla]):
        u=x-2.15+1.08*j
        curve('Hook',[(u,4.374,4.11),(u,4.315,4.045),(u,4.32,3.834),(u,4.282,3.764),(u,4.19,3.84)],.031,gold)
        mo=root('Hanging cup',(u+.114,4.249,3.485),rot=(0,rad([17,15,18,21,13][j]),0))
        tor('Loop',(-.305,0,.203),.158,.057,t,mo,face)
        lathe('Enamel cup',(0,0,-.12),[(.001,-.266),(.23,-.26),(.28,-.22),(.305,-.118),(.332,.31),(.343,.36),(.306,.36),(.25,.08),(.002,0)],t,mo,N=36,rough=.006)
        tor('Cream lip',(0,0,.22),.331,.019,vanilla,mo)
def canister(pos,r,h,m,cap,detail):
    x,y,z=pos;o=root('Kitchen tin',pos)
    lathe('Stoneware jar',(0,0,0),[(.001,.004),(.81*r,.008),(.96*r,.033),(r,.094),(r,h-.14),(.979*r,h-.089),(.917*r,h-.042),(.836*r,h-.033),(.828*r,h),(.01,h)],m,o,N=48,rough=.009)
    cyl('Canister lid',(0,0,h+.046),.962*r,.134,cap,.053,o)
    ball('Maple button',(0,0,h+.176),(.198*r,.198*r,.148*r),nut,o)
    tor('Rim',(0,0,h-.17),r,.023,detail,o,w=.003)
    tor('Rim',(0,0,.144),r,.023,detail,o,w=.004)
    flower('Embossed daisy',(0,-r-.008,h*.52),r*.378,detail,ochre,o)
    return o
for i,h in enumerate([1.46,1.17,1.55,.77,1.38,1.53]):
    canister((1.963+1.11*i,4.399,4.566),.458,h,[vanilla,ochre,terra,white,mint,vanilla][i],honey,terra if i in (0,3,5) else vanilla)
canister((3.33,1.28,0),.786,1.55,vanilla,terra,terra)
canister((4.64,1.921,0),.595,1.126,teal,ochre,vanilla)
# Flowers in a thrown terracotta pitcher
collect('08    Still life    /    Marigolds and pastries')
def leaf(a,b,r,col):
    mid=(V(a)+V(b))/2
    delta=V(b)-V(a)
    o=ball('Leaf',mid,(r,r*.33,delta.length*.51),col,rot=(0,atan2(delta.x,delta.z),0),N=24,w=.007)
    o.rotation_euler.x=-math.asin(delta.y/delta.length)
    curve('Leaf vein',[a,mid+V((0,-r*.323,0)),V(b)*.82+V(a)*.18],r*.052,leaf2 if col==leaf1 else leaf1,weights=[.6,1,.22])
def vase(x,y,sc):
    v=root('Earthenware jug',(x,y,0))
    lathe('Thrown pitcher',(0,0,0),[(.01,.004),(.374,.004),(.476,.054),(.553,.174),(.612,.724),(.609,.898),(.569,1.069),(.401,1.272),(.367,1.32),(.371,1.441),(.417,1.48),(.409,1.53),(.349,1.537),(.321,1.427),(.298,1.31),(.02,1.21)],terra,v,N=60,rough=.011)
    curve('Handle',[(.359,0,1.314),(.761,0,1.248),(.824,0,.894),(.541,0,.598)],.075,terra,v)
    for z,r in [(.32,.576),(.392,.589),(1.384,.377)]:
        tor('Stripes',(0,0,z),r,.021,vanilla,v,w=.005)
    for a in uv(12):
        ball('Dot',(.609*sin(a),.609*cos(a),.843),(.045,.045,.045),vanilla,v,N=12)
    v.scale=(sc,sc,sc)
    vlist=set(col.objects)
    def pt(a,b,c):return (x+a*sc,y+b*sc,c*sc)
    for i,(a,b,c,r,m) in enumerate([(-.78,.17,2.45,.362,ochre),(.79,.09,2.413,.31,white),(.51,.21,3.116,.35,yellow),(-.25,-.134,2.762,.38,vanilla),(.08,.1,3.464,.25,terra),(.257,-.306,2.218,.203,ochre),(-.667,.251,3.16,.195,yellow)]):
        to=pt(a,b,c)
        curve('Stem',[pt(.16*a,0,1.29),pt(.54*a,.051,(c+1.43)*.5),to],.031*sc,leaf1)
        flower('Zinnia',to,r*sc,m,terra if m in [ochre,yellow] else ochre,n=9,rot=(U(-.3,.24),0,U(-.68,.65)))
    for i,(a,b,c)in enumerate([(-1.13,-.086,2.109),(1.218,.187,2.132),(-.66,-.32,1.67),(.788,-.28,1.87),(.28,.265,2.996),(-.884,.26,2.798),(.12,-.43,1.96)]):
        leaf(pt(a*.09,0,1.384),pt(a,b,c),.193*sc,leaf1 if i%2 else leaf2)
    if x<0:
        vg=root('Flowers | packshot reset')
        for ob in [v]+list(set(col.objects)-vlist):
            if ob.parent is None and ob!=vg:ob.parent=vg
        key(vg,233,location=(0,0,0))
        key(vg,234,location=(-3.395,.21,0))
vase(-3.688,1.4,1.113)
vase(6.051,2.088,1.221)
# Gingham cloth, colour worked into the geometry
cloth=[clay('Gingham / '+s,s,.77,0,1.36) for s in ('FFF1CE','ED9772','D45230')]
def gingham(pos,size,theta,pitch):
    o=root('Gingham napkin',pos,rot=(0,0,theta))
    p,q=size;n,m=[int(k/pitch)*3 for k in size]
    def pt(i,j):
        x=p*(i/n-.5);y=q*(j/m-.5)
        return (x+.029*sin(4*y),y+.019*sin(6*x),.056+.022*sin(5*x+y*3)+.011*cos(12*y-x)+.011*cos(9*x-y))
    vs=[pt(i,j) for j in range(m+1)for i in range(n+1)]
    fs=[];ids=[]
    for j in range(m):
        for i in range(n):
            a=j*(n+1)+i;fs.append((a,a+1,a+n+2,a+n+1));ids.append((i//3)%2+(j//3)%2)
    ob=mesh('Checks',vs,fs,cloth[0],par=o)
    for mat in cloth[1:]:ob.data.materials.append(mat)
    ob.data.polygons.foreach_set('material_index',ids)
    md=ob.modifiers.new('Folded cloth','SOLIDIFY');md.thickness=.037
    for x in [0,n]:
        path('Hem',[pt(x,j)for j in range(m+1)],.019,vanilla,o)
    for y in [0,m]:
        path('Hem',[pt(i,y)for i in range(n+1)],.019,vanilla,o)
gingham((4.62,-2.173,0),(3.67,4.056),-.284,.254)
gingham((-5.37,-3.19,0),(2.56,3.563),.223,.227)
plate((4.26,-1.763,.084),1.367,vanilla)
crust=[clay('Baked / '+h,h,.49,0,1.22,True)for h in ('C66921','DE8029','EE9F3B','F2AF52','A74A1C')]
def croissant(pos,angle,sz):
    o=root('Croissant',pos,rot=(0,0,angle))
    for i in range(-4,5):
        u=i/4
        x=.988*sin(u*1.32);y=.236-1.035*(1-cos(u*1.37))
        w=.408-.256*abs(u)**1.46;h=w*.9
        n=root('Folds',(x,y,h*.89),o,(0,u*.164,-u*1.34))
        ball('Puff pastry',(0,0,0),(.311-.123*abs(u),w,h),crust[1 if abs(i)%2 else 2],n,N=36,w=.023)
        for j in (-1,1):
            tor('Flake',(j*(.102-.057*abs(u)),0,0),w*.91,.021 if abs(i)<3 else .013,crust[3 if j==1 else 0],n,(0,pi/2,j*rad(5)),44,1.053,.009)
        for j in range(4):
            x=U(-.08,.08);a=U(-1.24,1.241)
            ball('Crust pore',(x,w*.963*sin(a),h*.969*cos(a)),(.027,.043,.016),choose([crust[0],crust[3]]),n,(-a,0,U(-2,2)),12)
    o.scale=(sz,sz,sz)
croissant((4.18,-1.748,.312),-.46,1.03)
for i in range(24):
    a=U(.0,T);r=U(.811,1.093)
    ball('Crumb',(4.26+r*cos(a),-1.763+r*sin(a),.231+.22*(r-.742)),(.031,.023,.023),choose(crust),rot=(0,0,a),N=12)

