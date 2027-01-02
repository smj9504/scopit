"""One function per figure in public/figures/. Copy the closest one to start a new scene. See README.md."""
from props import *

def ice_dam():
    sl=.5 # slope
    D=1.3
    z=lambda x:.5+x*sl   # top of the roof deck
    # deck and rafters
    prism([(-.75,z(-.75)-.05),(4,z(4)-.05),(4,z(4)),(-.75,z(-.75))],0,D,'ply')
    for y in(0,.6,1.2): prism([(-.7,z(-.7)-.27),(4,z(4)-.27),(4,z(4)-.05),(-.7,z(-.7)-.05)],y,y+.09,tex('raftd','oak_veneer_01',.9,val=1.75,sat=.95,bump=.2,rot=(0,math.pi/2+math.atan(sl),0)))
    prism([(-.79,z(-.75)-.3),(-.72,z(-.75)-.3),(-.72,z(-.75)+.02),(-.79,z(-.75)+.02)],0,D,'plastic')
    # shingles
    n=22;L=(4+.8)/n
    for i in range(n):
        x=-.8+i*L
        for j in range(4):
            y0=(-.02 if i%2 else -.02-.17)+j*.36;a=max(-.02,y0);b=min(D+.01,y0+.35)
            if b>a: prism([(x,z(x)+.022),(x+L*1.35,z(x+L*1.35)+.004),(x+L*1.35,z(x+L*1.35)+.016),(x,z(x)+.05)],a,b,'shingle' if (i*7+j*3)%3 else 'shingle2',.003)
    # wall + ceiling
    box(0,.03,0,D,-1.5,.2,'siding');box(.03,.16,0,D,-1.5,.2,'insul',.02);box(.0,.2,0,D,.1,.2,'wood');box(.16,.19,0,D,-1.5,.06,'drywall')
    box(.19,4,0,D,.03,.06,'drywall')
    for y in(0,.6,1.2): box(.0,4,y,y+.08,.06,.26,'woodx')
    for y in(.09,.69): batt(.2,3.98,y,y+.5,.07,.24)
    # soffit
    box(-.72,0,0,D,-.12,-.09,'plastic')
    # snow
    pts=[(x,z(x)+.05) for x in [.55+i*.3 for i in range(12)]]+[(4,z(4)+.05)]
    top=[(4,z(4)+.52)]+[(x,z(x)+.47+.04*math.sin(x*3)) for x in [3.7-.3*i for i in range(9)]]+[(.95,z(.95)+.40),(.72,z(.72)+.28)]
    rough(prism(pts+top,.0,D,'snow',.05),.03,.35,.04)
    # trapped water and ice
    prism([(-.1,z(-.1)+.05),(.62,z(.62)+.05),(.62,z(.62)+.07),(-.1,z(.62)+.07)],.01,D,'water',.0)
    prism([(-.86,z(-.8)-.05),(-.1,z(-.1)+.05),(-.02,z(.62)+.075),(-.12,z(.62)+.16),(-.38,z(.62)+.13),(-.7,z(.1)+.06),(-.88,z(-.6)+.08)],0,D,'ice',.05)
    random.seed(3)
    for i in range(11): x=-.84+random.random()*.05;y=.05+i*.12;l=.18+random.random()*.36;cyl((x,y,z(-.8)-.02),(x,y,z(-.8)-.02-l),.032,'ice',0,r2=.003)
    # water path
    tube([(.35,-.02,z(.35)+.03),(.36,-.03,z(.35)-.1),(.42,-.03,.3),(.5,-.03,.06)],.014,'waterv',.06)
    for q in((.5,-.05,-.16),(.5,-.05,-.52),(.5,-.05,-.95)): drop(q,.045)
    box(.3,.8,-.004,.4,.022,.032,'stain',0)
    for x in(1.7,2.5,3.3): arrow((x,-.06,.42),(x,-.06,z(x)-.38),'heat',.022)
    view((1.3,0,.62),5.5,az=-20,el=12)
    label((1.6,0,z(1.6)+.35),(40,80),'Snow')
    label((.25,0,z(.4)+.04),(40,190),'Trapped water');label((-.6,0,z(-.3)+.05),(40,310),'Ice dam',bold=True)
    label((2.5,-.06,.55),(690,640),'Warm air leaks up',sub='and melts the snow')
    label((.56,-.05,-.7),(560,800),'Water drips inside')
def toilet():
    box(-1.6,1.9,1.0,1.06,0,2.0,'paint',0);box(-1.6,1.9,-1.2,1.0,-.08,0,'wood',0)
    fl='ftile';box(-1.6,1.9,-1.2,1.0,0,.012,fl,0)
    # tank, cut open
    x0,x1,y0,y1=-.27,.27,.72,.95
    box(x0,x1,y1-.02,y1,.55,.98,'porcelain',.01);box(x0,x0+.025,y0,y1,.55,.98,'porcelain',.01);box(x1-.025,x1,y0,y1,.55,.98,'porcelain',.01);box(x0,x1,y0,y1,.53,.56,'porcelain',.01)
    box(x0+.02,x1-.02,y0+.03,y1-.02,.56,.84,mat('wtank','#7fb9ee',.05,trans=.8,ior=1.1,alpha=.55),0)
    box(x0-.02,x1+.02,y0-.02,y1+.01,.985,1.03,'porcelain',.012)
    cyl((-.13,.83,.56),(-.13,.83,.9),.022,'plastic');cyl((-.13,.83,.9),(-.13,.83,.94),.042,'blue')
    cyl((.03,.83,.56),(.03,.83,.88),.017,'plastic');cyl((.09,.8,.56),(.09,.8,.585),.055,'plastic');cyl((.09,.8,.585),(.09,.8,.61),.062,'red')
    tube([(.09,.8,.61),(.1,.8,.75),(.17,.79,.88)],.005,'metal')
    # bowl
    prof=[(.0,.02),(.16,.0),(.165,.03),(.14,.12),(.125,.2),(.15,.29),(.215,.37),(.235,.42),(.235,.435),(.19,.435),(.17,.38),(.1,.28),(0,.24)]
    lathe(prof,(0,.42,0),'porcelain',1,1.35);box(-.13,.13,.6,.86,.0,.34,'porcelain',.05);box(-.2,.2,.62,.93,.33,.55,'porcelain',.04)
    lathe([(.15,.44),(.24,.44),(.245,.455),(.23,.468),(.16,.468),(.15,.455),(.15,.44)],(0,.42,0),'plastic',1,1.35)
    o=ball((0,.76,.72),.24,'plastic',(1,.1,1.25),(math.radians(-8),0,0));bpy.data.objects.remove(o)
    tube([(.17*math.cos(a),.42+.232*math.sin(a),.012) for a in [i*math.pi/24 for i in range(48)]],.014,'red',cyclic=True)
    # supply
    cyl((-.42,1.0,.2),(-.42,.9,.2),.02,'chrome');cyl((-.42,1.0,.2),(-.42,.985,.2),.05,'chrome');ball((-.42,.88,.2),.032,'chrome');ball((-.42,.8,.2),.035,'chrome',(1.3,.4,.8));cyl((-.42,.88,.2),(-.42,.8,.2),.012,'chrome')
    tube([(-.42,.88,.2),(-.42,.88,.36),(-.2,.86,.4),(-.13,.84,.53)],.014,mat('braid','#aeb3b8',.35,.8,bump=(160,.9)),.1)
    view((.16,.4,.56),2.0,az=-24,el=20)
    label((.09,.76,.6),(770,130),'Flapper',bold=True,sub='Worn: toilet keeps\nrunning')
    label((-.42,.8,.2),(30,760),'Shut-off valve',bold=True,sub='Clockwise closes it');label((-.38,.88,.38),(20,430),'Supply line',bold=True)
    label((.17,.3,.02),(770,700),'Seal at the base',bold=True,sub='Water here: stop\nusing it')

def handles():
    box(-3,3,.35,.4,-2.2,2.4,'paint',0)
    for z,cl in((.55,False),(-.62,True)): cyl((-1.7,0,z),(-.1,0,z),.055,'copper');valve((-1.0,0,z),.06,closed=cl,k=1.25)
    cyl((.2,0,.0),(1.7,0,.0),.055,'copper');valve((.95,0,0),.06,wheel=True,k=1.5,h='red')
    view((0,0,0),3.35,az=-10,el=28)
    note((300,90),'Lever',an='middle',bold=True);note((900,90),'Wheel',an='middle',bold=True)
    note((300,445),'Open: along the pipe',an='middle');note((300,850),'Closed: across it',an='middle');note((900,640),'Clockwise until\nit stops',an='middle')
def water_line():
    D=1.2;ground([(-3.6,-.98),],D,0,1.75);box(-1,-.82,0,D,-1.75,.15,'concrete');box(-.82,2.6,0,D,-1.75,-1.62,'concrete');box(-.82,2.6,D,D+.1,-1.62,-.1,'concrete');box(-1,2.6,0,D,-.1,.02,'woodx');box(-1,-.86,0,D,.02,1.6,'siding');box(-.86,2.6,D,D+.08,.02,1.6,'backw')
    y=.35
    y=-.03;box(-2.62,-2.08,-.012,.1,-1.45,.01,'dark',0);box(-2.66,-2.6,-.03,.1,-1.45,.01,'concrete');box(-2.1,-2.04,-.03,.1,-1.45,.01,'concrete')
    tube([(-3.55,y,-1.25),(.35,y,-1.25),(.35,y,.72),(1.75,y,.72),(1.75,y,.95)],.045,'copper',.12);cyl((-3.6,0,-1.25),(-3.35,0,-1.25),.2,'dark');cyl((-3.45,-.02,-1.25),(-3.45,1.2,-1.25),.2,'metal')
    box(-2.68,-2.02,-.05,.5,.0,.05,'metal',.01);cyl((-2.35,-.12,-1.25),(-2.35,.05,-1.25),.17,'brass',.02);cyl((-2.35,-.14,-1.25),(-2.35,-.12,-1.25),.13,'paper')
    valve((-.35,y,-1.25),.06,wheel=True,k=1.25);cyl((.35,y,-.78),(.35,y,-.5),.1,'brass',.02);cyl((.35,y,-.64),(.35,-.2,-.64),.05,'brass')
    box(1.1,2.45,.15,1.1,.02,.85,'cream');box(1.05,2.5,.1,1.15,.85,.9,'stone');tube([(1.75,.75,.9),(1.75,.75,1.25),(1.75,.4,1.25),(1.75,.4,1.15)],.03,'chrome',.1)
    view((-.5,0,-.25),6.5,az=-14,el=14)
    label((-2.35,-.12,-1.1),(110,170),'Outside valve\nand meter');label((-3.45,0,-1.25),(60,860),'Street main')
    label((-.35,y,-1.0),(480,860),'Main shut-off valve',bold=True);label((.44,-.05,-.64),(780,560),'Pressure\nreducing valve');label((1.75,.4,1.2),(760,110),'Every faucet')
def freeze():
    house(2.2,2,(0,1.9),1.35,base=.95);ground([(-3.4,-2.2),(2.2,3.4)],2.1,-.25,.85)
    y=.35;b='waterv';tube([(-1.15,.1,2.2),(1.15,.1,2.2)],.05,b);tube([(-1.95,y,.1),(-1.95,y,1.35),(-1.55,y,1.35)],.05,b,.1);tube([(1.9,y,.5),(2.5,y,.5),(2.5,y,.38)],.05,b,.06);tube([(-1.6,y,-.4),(1.7,y,-.4)],.05,b)
    box(-1.7,-.5,.3,1.0,0,.8,'cream');box(-1.75,-.45,.25,1.05,.8,.86,'stone');box(-1.12,-1.08,.28,.3,.05,.75,'dark',0)
    batt(-2.0,2.0,.25,1.9,1.9,2.1);prop('electric_stove',.15,1.5,0,h=.82);prop('potted_plant_02',-1.45,.7,.86,h=.32);prop('potted_plant_04',1.0,1.75,.78,h=.2);prop('brass_pot_01',.0,1.45,.82,h=.16)
    ball((2.5,y,.55),.07,'red',(1,1,.4));win(.5,1.5,.8,1.5,1.9)
    view((0,0,.95),7.2,az=-14,el=9)
    num((0,.1,2.45),1);num((-1.95,-.02,.95),2);num((2.85,0,.5),3);num((0,0,-.4),4)
    note((40,70),'1  Attic');note((1160,70),'2  Outside wall',an='end');note((40,870),'4  Crawl space or basement');note((1160,870),'3  Outdoor faucet',an='end')
def frost():
    D=2.0;hw=2.6;p,d=slope(-hw-.2,-.1,0,1.75,0,D,sh=True);slope(hw+.2,-.1,0,1.75,0,D)
    for y in(0,.62,1.24,1.86): prism([(-hw,0),(hw,0),(hw-.32,.18),(-hw+.32,.18)],y,y+.07,'woodx')
    box(-hw,hw,0,D,-.05,0,'drywall')
    for a,b in((-2.35,-1.52),(-1.08,-.36),(.36,1.06),(1.54,2.35)): batt(a,b,.09,.6,.0,.17)
    for y in(.71,1.33): batt(-2.35,2.35,y,y+.5,.0,.17)
    random.seed(1)
    for s in(-1,1):
        for i in range(8):
            t=.55+i*.33;x=s*(-hw-.2+t*.8287) ;z=-.1+t*.5597-.1
            for y in(.02,.33): 
                cyl((x,y,z+.05),(x,y,z-.1),.012,'metal',0)
                for k in range(5): ball((x+random.uniform(-.05,.05),y+random.uniform(-.04,.04),z-.08+random.uniform(-.05,.06)),.035,'ice')
    cyl((-1.3,.36,-.06),(-1.3,.36,.2),.13,'metal');ball((-1.3,.36,-.09),.09,'hot');box(-.3,.3,.1,.62,-.06,.05,'cream');cyl((1.3,.36,-.09),(1.3,.36,.16),.16,'plastic')
    for x in(-1.3,0,1.3): arrow((x,.2,.24),(x,.2,.85),'heat',.028)
    view((0,0,.55),6.3,az=-10,el=8)
    label((-1.2,.02,.72),(40,90),'Frost on nails and\nroof boards',bold=True)
    label((-1.3,.2,-.12),(180,760),'Light');label((0,.2,-.07),(530,760),'Hatch');label((1.3,.2,-.1),(850,760),'Bath fan');note((600,850),'Warm, moist house air leaks up',an='middle')
def snowload():
    D=2.0;hw=2.5;sag=lambda x,k:-k*(1-(x/hw)**2);X=[-hw+i*.25 for i in range(21)]
    prism([(x,2.1+sag(x,.2)) for x in X]+[(x,2.3+sag(x,.2)) for x in X[::-1]],0,D,'woodx');prism([(x,2.3+sag(x,.2)) for x in X]+[(x,2.36+sag(x,.2)) for x in X[::-1]],-.02,D,'dark')
    rough(prism([(x,2.36+sag(x,.2)) for x in X]+[(x,2.95+.09*math.sin(x*2.1)-.12*(abs(x)/hw)**4) for x in X[::-1]],0,D,'snow',.05),.04,.4,.05)
    prism([(x,1.86+sag(x,.34)) for x in X]+[(x,1.9+sag(x,.34)) for x in X[::-1]],0,D,'drywall')
    box(-hw,-hw+.15,0,D,0,2.1,'siding');box(hw-.15,hw,0,D,0,2.1,'siding');box(-hw,hw,D,D+.1,0,2.1,'paint',0);box(-hw,hw,0,D,-.12,0,'floorw')
    tube([(1.5,1.97,1.62),(1.4,1.97,1.4),(1.56,1.97,1.2),(1.42,1.97,.98),(1.54,1.97,.75),(1.46,1.97,.6)],.022,'dark')
    box(-1.75,-.65,1.9,1.99,0,1.6,'plastic');o=box(-1.68,-.75,1.8,1.86,.02,1.5,'cream',rot=(0,.05,0));ball((-.88,1.75,.75),.04,'brass')
    stain(-.35,.35,.1,.8,1.545);picture(.55,1.96,.95,.6);prop('Sofa_01',-.05,1.45,0,w=1.45);prop('potted_plant_01',2.05,1.5,0,h=.75)
    for z in(1.3,.95,.5): drop((0,.4,z),.05)
    lathe([(0,.01),(.17,.0),(.21,.28),(.19,.28),(.155,.03),(0,.03)],(0,.4,0),'blue')
    view((0,0,1.35),6.6,az=-10,el=7)
    num((-.75,0,1.45),1);num((.32,.4,1.0),2);num((1.12,1.9,1.05),3);num((-1.95,1.7,1.0),4)
    note((40,800),'1  Sagging ceiling');note((40,860),'2  Dripping water');note((660,800),'3  New cracks');note((660,860),'4  Doors that stick')
def travel():
    house(2.4,2,(0,1.9),1.6);box(.35,.85,.0,.5,2.7,4.0,'brick');box(.3,.9,-.05,.55,4.0,4.08,'concrete')
    batt(-2.2,2.2,.1,1.95,1.9,2.12)
    tube([(.88,-.06,2.92),(1.25,-.08,2.62),(1.72,-.08,2.3),(1.78,-.08,1.95)],.03,'waterv',.06);box(1.35,2.1,-.006,.05,1.796,1.904,mat('wetedge','#b48a4e',.9,noise=(5,.3,'#8f6630')),.015)
    for z in(1.5,1.05,.6): drop((1.75,-.02,z),.055)
    prop('Sofa_01',-1.15,1.35,0,w=1.75);prop('side_table_01',.1,1.5,0,h=.45);prop('potted_plant_02',.1,1.5,.45,h=.42);picture(.35,1.96,.98,.7);win(-1.6,-.7,1.0,1.65,1.92);tube([(.86,-.04,3.0),(.95,-.04,2.93)],.045,'red')
    view((-.1,0,1.85),6.7,az=-12,el=9)
    label((.92,-.04,2.98),(850,80),'Water gets\nin here',bold=True);label((1.4,-.08,2.5),(950,270),'Runs along\nthe wood');label((1.75,0,1.8),(530,560),'Shows up here',bold=True)
def ground_check():
    hw=2.2;D=3
    box(-hw,hw,0,D,0,2,'siding');
    for i in range(12): box(-hw-.012,hw+.012,-.012,0,.02+i*.165,.17+i*.165,'siding',.008)
    # gable roof, ridge along X
    P_=lambda t,h:(-.35+t*.82-h*.57,1.9+t*.57+h*.82)
    def yz(pts,x0,x1,ma,b=.003):
        v=[(x0,a,c) for a,c in pts]+[(x1,a,c) for a,c in pts];n=len(pts);f=[tuple(range(n)),tuple(range(2*n-1,n-1,-1))]+[(i,i+n,(i+1)%n+n,(i+1)%n) for i in range(n)]
        me=bpy.data.meshes.new('q');me.from_pydata(v,[],f);me.update();o=bpy.data.objects.new('q',me);bpy.context.collection.objects.link(o);bpy.context.view_layer.objects.active=o;bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.mesh.normals_make_consistent(inside=False);bpy.ops.object.mode_set(mode='OBJECT');return fin(o,ma,b)
    yz([P_(0,-.08),P_(2.3,-.08),P_(2.3,0),P_(0,0)],-hw-.3,hw+.3,'ply');yz([(-.05,1.95),(D+.05,1.95),(D/2,3.15)],-hw,hw,'siding')
    yz([(D+.35,1.9),(1.52,3.2),(1.52,3.12),(D+.35,1.82)],-hw-.3,hw+.3,'shingle')
    gone={(5,3),(5,4),(6,3),(6,4),(4,4),(7,4)}
    for i in range(11):
        for j in range(15):
            x=-hw-.32+j*.36-(.18 if i%2 else 0);a,b=max(-hw-.3,x),min(hw+.3,x+.35)
            if b>a+.02 and (i,j) not in gone: yz([P_(i*.205-.03,.02),P_((i+1)*.205+.04,.004),P_((i+1)*.205+.04,.014),P_(i*.205-.03,.045)],a,b,'shingle' if (i*5+j*3)%4 else 'shingle2')
    box(.95,1.45,.95,1.4,2.5,3.7,'brick');box(.9,1.5,.9,1.45,3.7,3.78,'concrete');yz([P_(1.42,.03),P_(1.72,.03),P_(1.72,.09),P_(1.42,.09)],.88,1.52,'red')
    o=cyl((-hw-.3,-.42,1.72),(hw+.3,-.42,1.86),.07,'plastic');cyl((hw+.1,-.38,1.8),(hw+.1,-.1,.1),.05,'plastic')
    prop('tree_small_02',-.95,.35,2.46,h=1.7,tilt=(-20,75))
    win(-1.75,-.75,.75,1.6,-.06);win(1.0,1.8,.75,1.6,-.06);box(-.3,.6,-.05,.0,.05,1.65,'plastic');door(-.23,.53,.08,1.58,-.08,'blue')
    ground([(-3.0,3.0)],3.6,0,.2,-1.6)
    for x,y,r in((-1.6,-1.0,.4),(-1.2,-1.25,1.1),(-2.0,-1.2,2)): o=box(x-.16,x+.16,y-.09,y+.09,.0,.02,'shingle',rot=(.1,.05,r))
    view((0,0,1.35),8.6,az=-20,el=17)
    num((-1.25,0,2.95),1);num((1.75,.9,3.1),2);num((-2.4,-.5,1.55),3);num((-.35,.1,2.75),4);num((-1.55,-1.5,.3),5)
    note((40,60),'1  Missing shingles');note((660,60),'2  Loose flashing');note((40,820),'3  Loose gutter');note((660,820),'4  Branch on the roof');note((40,878),'5  Shingle pieces on the ground')
def flashing():
    sl=.45;p,d=slope(-2.2,-.6,2.4,1.47,0,2.4,raf=False);z=lambda x:-.6+(x+2.2)*sl
    prism([(-2.2,-1.1),(2.4,-1.1),(2.4,1.4),(-2.2,-.66)],0,2.4,'backw',0)
    box(-1.35,-.55,.5,1.3,-.4,1.95,'brick');box(-1.42,-.48,.43,1.37,1.95,2.05,'concrete')
    prism([(-1.42,z(-1.42)+.03),(-.45,z(-.45)+.03),(-.45,z(-.45)+.3),(-1.42,z(-1.42)+.3)],.46,.485,'steel');box(-1.42,-1.36,.46,1.34,z(-1.42),z(-1.42)+.32,'steel')
    o=prism([(-.62,z(-.62)+.03),(-.42,z(-.42)+.05),(-.36,z(-.42)+.42),(-.58,z(-.62)+.34)],.34,.36,'red')
    for y in(.62,.8,.98): prism([(-1.95,z(-1.95)+.047),(-1.42,z(-1.42)+.047),(-1.42,z(-1.42)+.053),(-1.95,z(-1.95)+.053)],y+.02*math.sin(y*9),y+.03,'rust',0)
    cyl((1.2,.8,.7),(1.2,.8,1.9),.12,'pvc');lathe([(.34,-.02),(.16,.18),(.135,.3),(.125,.3)],(1.2,.8,z(1.2)+.1),'rubber');prism([(.85,z(.85)+.04),(1.6,z(1.6)+.04),(1.6,z(1.6)+.055),(.85,z(.85)+.055)],.42,1.18,'steel');tube([(1.03,.66,z(1.2)+.22),(1.09,.64,z(1.2)+.31),(1.06,.65,z(1.2)+.4)],.014,'red')
    view((.05,.4,.55),5.0,az=-24,el=24)
    label((-.45,.34,z(-.45)+.3),(480,70),'Metal pulled\naway',bold=True);label((-1.75,.7,z(-1.75)+.05),(30,800),'Rust streaks');label((1.06,.65,z(1.2)+.33),(800,720),'Cracked collar',bold=True)
def flatroof():
    D=1.6;hw=2.8;x=-1.5
    for a,b in((-hw,x-.05),(x+.05,hw)): box(a,b,0,D,1.62,1.67,'black',.01)
    box(-hw,hw,0,D,1.32,1.6,'cream');
    n=28
    for i in range(n): a=-hw+i*2*hw/n;prism([(a,1.2),(a+.05,1.29),(a+.12,1.29),(a+.17,1.2),(a+.2,1.2),(a+.2,1.215),(a+.175,1.215),(a+.125,1.305),(a+.045,1.305),(a,1.215)],0,D,'steel',0)
    for s in(-1,1): box(min(s*hw,s*(hw+.25)),max(s*hw,s*(hw+.25)),0,D,-1.1,2.05,'brick');box(min(s*(hw-.05),s*(hw+.3)),max(s*(hw-.05),s*(hw+.3)),-.03,D+.03,2.05,2.12,'steel')
    box(-hw,hw,D,D+.1,-1.1,1.2,'backw',0);box(-hw,hw,0,D,-1.2,-1.1,'concrete')
    for i in range(7): box(-hw+i*.8+.02,-hw+(i+1)*.8-.02,.0,D,.52,.56,'drywall');box(-hw+i*.8-.02,-hw+i*.8+.02,-.01,D,.51,.57,'steel',0)
    box(-hw,hw,.3,.36,.95,1.18,'dark')
    ball((x,.6,1.68),1,'water',(.75,.6,.035));o=box(x+.03,x+.42,.0,D,1.71,1.735,'black',rot=(0,-.22,0))
    tube([(x,-.03,1.66),(x,-.03,1.48),(.75,-.03,1.36),(.95,-.03,1.2),(.95,-.03,.6)],.03,'waterv',.12);stain(.55,1.35,.0,.6,.505)
    for z in(.2,-.25,-.75): drop((.95,-.02,z),.055)
    lathe([(0,.01),(.17,.0),(.21,.28),(.19,.28),(.155,.03),(0,.03)],(.95,.3,-1.1),'blue')
    view((0,0,.45),6.7,az=-10,el=12)
    label((x,-.03,1.7),(40,90),'Water gets in at an open seam',bold=True);label((-.2,-.03,1.42),(330,420),'Travels under the covering') if False else None
    label((.95,-.02,.05),(270,560),'Drips several\nfeet away',bold=True);label((-.2,-.03,1.43),(690,170),'Travels under it')
def bath():
    hw=2.3;D=1.8;box(-hw,hw,D,D+.1,0,2,'paint',0);box(-hw,hw,D,D+.1,-1.75,-.35,'backw',0);box(-hw,hw,0,D,0,.03,'ftile',0);box(-hw,hw,0,D,-.05,0,'ply');box(-hw,hw,0,D,-.38,-.35,'drywall');prop('potted_plant_04',2.05,1.5,.03,h=.35)
    for y in(.55,1.1,1.7): box(-hw,hw,y,y+.06,-.35,-.05,'woodx')
    for s in(-1,1): box(min(s*hw,s*(hw+.12)),max(s*hw,s*(hw+.12)),0,D,-1.75,2,'siding')
    tub(-2.05,.5,.03,1.6);cyl((-1.9,1.75,1.1),(-1.9,1.35,1.55),.025,'chrome');cyl((-1.9,1.35,1.55),(-1.9,1.28,1.45),.07,'chrome');wc(1.0,.7,.03,1.15)
    tube([(-.75,.2,-.02),(-.75,.2,-.2),(2.2,.2,-.26)],.055,'pvc',.08);tube([(1.0,.2,0),(1.0,.2,-.2)],.07,'pvc');tube([(-2.2,.1,-.14),(-.1,.1,-.14),(-.1,.1,-.3)],.028,'copper',.05)
    box(-.95,.35,-.006,.05,-.384,-.346,mat('wetedge','#b48a4e',.9,noise=(5,.3,'#8f6630')),.015)
    for x,z in((-.55,-.6),(-.1,-.75),(-.55,-1.05),(-.1,-1.25)): drop((x,.1,z),.05)
    view((0,0,.1),6.1,az=-12,el=13)
    num((-.75,-.02,-.2),1);num((1.0,-.02,-.2),2);num((-1.7,-.02,-.14),3)
    note((40,70),'1  Tub or shower drain');note((40,130),'2  Toilet');note((660,70),'3  Supply pipe');label((.2,.0,-.39),(700,760),'Ceiling stain below',bold=True)
def shower():
    box(-1.0,-.86,0,1.4,-.2,2.4,'wood') if False else None
    for y in(0,.6,1.2): box(-1.05,-.87,y,y+.07,0,2.4,'wood')
    box(-1.1,-1.05,0,1.4,0,2.4,'drywall');box(-.87,-.81,0,1.4,0,2.4,'concrete')
    n=0
    for i in range(8):
        for j in range(5):
            if (i,j) in((4,0),): continue
            box(-.81,-.77,j*.285+.004,(j+1)*.285-.004,.32+i*.265+.004,.32+(i+1)*.265-.004,'tile',.006)
    box(-.8,1.5,0,1.4,.06,.14,'porcelain',.02);box(-.8,-.74,0,1.4,.06,.31,'porcelain',.02);box(1.42,1.54,0,1.4,.0,.45,'porcelain',.03)
    box(-1.3,1.9,0,1.4,-.06,.0,'ply');box(-1.3,1.9,.0,.07,-.32,-.06,'woodx');box(-1.3,1.9,1.2,1.27,-.32,-.06,'woodx');box(-1.3,1.9,0,1.4,-.36,-.32,'drywall')
    tube([(-.77,.7,2.15),(-.4,.7,2.2),(-.25,.7,2.05)],.03,'chrome',.1);cyl((-.27,.7,2.08),(-.2,.7,1.98),.11,'chrome',r2=.13);random.seed(2)
    for i in range(26): t=random.random();drop((-.2+random.uniform(-.1,.6)*t,.7+random.uniform(-.3,.3)*t,1.9-t*1.6),.022)
    tube([(-.75,-.02,1.51),(-.86,-.02,1.51)],.022,'waterv');tube([(-.74,-.02,.33),(-.86,-.02,.3)],.022,'waterv');tube([(-.89,-.03,1.5),(-.89,-.03,.02),(-.95,-.03,-.3)],.035,'waterv',.04);box(-1.28,-.55,-.006,.05,-.364,-.318,mat('wetedge','#b48a4e',.9,noise=(5,.3,'#8f6630')),.015)
    drop((-.95,-.03,-.55),.05);drop((-.95,-.03,-.8),.05)
    view((.45,.3,.85),4.0,az=-4 if False else 14,el=12)
    label((-.79,-.02,1.51),(560,330),'Missing or\ncracked grout',bold=True);label((-.77,-.02,.32),(560,560),'Cracked caulk',bold=True);label((-.92,-.03,-.4),(360,870),'Stain on the ceiling below')

def sink():
    hw=1.15;D=1.0
    box(-hw,-hw+.05,0,D,0,1.3,'cream');box(hw-.05,hw,0,D,0,1.3,'cream');box(-hw,hw,D-.04,D,0,1.3,'paint');box(-hw,hw,0,D,0,.06,'cream')
    for a,b in((-hw-.05,-.6),(.6,hw+.05)): box(a,b,-.04,D+.04,1.3,1.37,'stone',.01)
    box(-.6,.6,.86,D+.04,1.3,1.37,'stone',.01)
    box(-.6,-.565,0,.84,.92,1.38,'steel',.01);box(.565,.6,0,.84,.92,1.38,'steel',.01);box(-.6,.6,.8,.84,.92,1.38,'steel',.01);box(-.6,.6,0,.84,.9,.94,'steel',.01)
    tube([(0,.92,1.37),(0,.92,1.85),(0,.45,1.85),(0,.45,1.72)],.035,'chrome',.14)
    for x,c in((-.85,0),(-.62,0)):
        cyl((x,D,.42),(x,.72,.42),.02,'chrome');ball((x,.7,.42),.045,'chrome');cyl((x,.7,.42),(x,.58,.42),.014,'chrome');ball((x,.57,.42),.05,'chrome',(1.4,.4,.8));tube([(x,.7,.46),(x,.76,.7),(x*.95,.9,.88),(x*.12,.91,1.3)],.02,'blue',.15)
    y=.4;cyl((0,y,.78),(0,y,.9),.1,'pvc');cyl((0,y,.86),(0,y,.905),.13,'pvc');tube([(0,y,.8),(0,y,.3),(.32,y,.3),(.32,y,.55),(.7,y,.55),(.7,D,.55)],.05,'pvc',.15)
    for p,q in(((0,y,.6),(0,y,.67)),((.32,y,.42),(.32,y,.49)),((.44,y,.55),(.51,y,.55))): cyl(p,q,.075,'pvc')
    view((.5,.3,.86),3.75,az=-14,el=11)
    prop('multi_cleaner_bottle',.72,.55,.06,h=.4)
    label((-.62,.57,.42),(40,800),'Supply side',bold=True,sub='Drips even with the faucet off');label((.32,y-.05,.34),(860,600),'Drain side',bold=True,sub='Leaks only when\nwater drains')
    note((560,90),'Close both small valves first')
def disposal():
    def unit(x,z,rot=None):
        obs=[cyl((0,0,.62),(0,0,.74),.17,'steel'),lathe([(0,.0),(.24,.0),(.27,.04),(.27,.2),(.255,.24),(.27,.28),(.27,.5),(.2,.62),(0,.62)],(0,0,0),'dark'),lathe([(.272,.21),(.278,.24),(.272,.27)],(0,0,0),'steel')]
        obs+=[cyl((.24,0,.42),(.42,0,.42),.05,'pvc'),cyl((.13,-.1,-.025),(.13,-.1,.01),.035,'red',.008),cyl((0,0,-.012),(0,0,.01),.055,'chrome',v=6),cyl((0,0,-.016),(0,0,-.01),.034,'black',0,v=6)]
        bpy.context.view_layer.update();e=bpy.data.objects.new('e',None);bpy.context.collection.objects.link(e)
        for o in obs: o.parent=e
        e.location=(x,0,z)
        if rot:e.rotation_euler=rot
    unit(-.62,-.1);box(-1.05,-.2,-.35,.35,.62,.68,'steel');tube([(-.62,0,-.11),(-.62,0,-.24),(-.36,-.05,-.24)],.018,'chrome',.03)
    unit(.55,.12,(math.radians(-82),0,0))
    view((0,0,.1),2.35,az=0,el=6)
    note((285,70),'From the side',an='middle',bold=True);note((880,70),'From below',an='middle',bold=True)
    label((-.42,-.04,-.24),(60,760),'Hex wrench: move it\nback and forth');label((.55,-.03,.12),(560,760),'Hex\nsocket');label((.68,-.06,.225),(800,760),'Red reset\nbutton',bold=True)
def dishwasher():
    D=1.1
    box(-1.4,-1.35,0,D,0,1.35,'cream');box(-.05,0,0,D,0,1.35,'cream');box(-1.4,0,D-.04,D,0,1.35,'paint');box(-1.4,0,0,D,0,.06,'cream');box(-1.45,1.35,-.04,D+.04,1.35,1.42,'stone',.01)
    for x0,x1,y0,y1 in((-1.15,-1.12,.15,.85),(-.33,-.3,.15,.85),(-1.15,-.3,.82,.85)): box(x0,x1,y0,y1,.98,1.35,'steel')
    box(-1.15,-.3,.15,.85,.96,.99,'steel');tube([(-.72,1.0,1.42),(-.72,1.0,1.85),(-.72,.55,1.85),(-.72,.55,1.75)],.03,'chrome',.12)
    tube([(-.72,.4,.96),(-.72,.4,.5),(-.95,.4,.5),(-.95,.4,.7),(-1.15,1.0,.7)],.045,'pvc',.1)
    # machine
    for b in((.02,.07,0,D,.18,1.33),(1.23,1.28,0,D,.18,1.33),(.02,1.28,D-.05,D,.18,1.33),(.02,1.28,0,D,1.28,1.33),(.02,1.28,0,D,.18,.24)): box(*b,'steel')
    tube([(.09,-.01,.27),(.09,-.01,1.25),(1.21,-.01,1.25),(1.21,-.01,.27)],.02,'red',.05)
    o=box(.03,1.27,-1.12,-.02,.14,.22,'steel',.02);box(.2,1.1,-1.0,-.15,.215,.225,'dark',0)
    for z in(.5,.88):
        tube([(.12,.05,z),(1.18,.05,z),(1.18,.95,z),(.12,.95,z)],.01,'metal',cyclic=True)
        for i in range(12): cyl((.16+i*.09,.05,z),(.16+i*.09,.95,z),.006,'metal',0)
        for i in range(7): cyl((.25+i*.13,.4,z+.13),(.27+i*.13,.4,z+.13),.12,'porcelain')
    box(.05,1.25,.1,D-.1,.0,.12,'black');cyl((.4,.05,.07),(.4,.3,.07),.05,'metal')
    tube([(.2,.7,.08),(-.2,.6,.1),(-.35,.45,.75),(-.5,.42,.78),(-.7,.4,.7)],.028,'dark',.12);tube([(.2,.5,.04),(-.35,.35,.08),(-.5,.8,.3),(-.5,1.0,.35)],.016,'blue',.12);ball((-.5,.97,.36),.05,'chrome');ball((-.5,.86,.36),.045,'red',(1.4,.4,.8))
    view((-.02,0,.9),4.0,az=-16,el=17)
    num((1.36,-.05,.8),1);num((-.24,.4,.62),2);num((-.62,.8,.2),3);num((-.04,-.1,.02),4)
    note((22,70),'1  Door seal');note((22,126),'2  Drain hose');note((480,70),'3  Supply line and valve');note((480,130),'4  Parts underneath')
def washer():
    box(-3,3,1.0,1.05,-.5,3.5,'paint',0);box(-3,3,-1.5,1.0,-.06,0,'ftile',0)
    box(-.95,.35,-.35,.62,.03,1.35,'plastic',.04);box(-.95,.35,.42,.62,1.35,1.55,'plastic',.03);cyl((-.3,-.37,.72),(-.3,-.34,.72),.42,'metal',.01);cyl((-.3,-.39,.72),(-.3,-.36,.72),.33,'screen',.02)
    for i in range(3): cyl((-.7+i*.25,-.38,1.24),(-.7+i*.25,-.34,1.24),.04,'dark')
    box(.62,1.32,.95,1.0,1.55,2.05,'plastic',.02);box(.67,1.27,.94,.99,1.6,2.0,'cream',.01)
    for x,c in((.8,'red'),(1.14,'blue')): cyl((x,.96,1.85),(x,.8,1.85),.03,'brass');ball((x,.8,1.85),.045,'brass');cyl((x,.8,1.85),(x,.7,1.85),.012,'brass');ball((x,.69,1.85),.06,c,(1.3,.35,.8))
    tube([(.8,.8,1.82),(.8,.78,1.3),(.5,.75,.9),(.42,.7,1.15),(.35,.64,1.15)],.022,'red',.18);tube([(1.14,.8,1.82),(1.14,.76,1.1),(.62,.75,.7),(.42,.7,1.0),(.35,.64,1.0)],.022,'blue',.18)
    tube([(.97,.93,1.68),(.97,.8,1.7),(1.0,.72,1.2),(.8,.7,.4),(.4,.68,.4),(.3,.6,.4)],.035,'dark',.14)
    prop('multi_cleaner_bottle',-.7,.1,1.35,h=.36);prop('wicker_basket_01',-.2,.05,1.35,w=.5)
    view((.62,.4,1.2),4.1,az=20,el=12)
    label((.8,.69,1.88),(200,90),'Two water valves',bold=True,sub='Clockwise stops the water');label((1.14,.76,1.35),(880,300),'Supply hoses',bold=True,sub='Always under\npressure');label((.93,.7,.62),(880,640),'Drain hose',bold=True,sub='Dirty wash\nwater')
def heater():
    box(-3,3,1.0,1.05,-.5,4,'backw',0);box(-3,3,-1.5,1.0,-.06,0,'concrete',0)
    lathe([(0,.12),(.44,.12),(.46,.15),(.46,1.95),(.43,2.02),(0,2.06)],(-.1,.3,0),'plastic');
    for a in(.8,2.3,3.9,5.5): cyl((-.1+.36*math.cos(a),.3+.36*math.sin(a),0),(-.1+.36*math.cos(a),.3+.36*math.sin(a),.13),.03,'dark')
    lathe([(0,.0),(.6,.0),(.62,.07),(.6,.07),(.58,.02),(0,.02)],(-.1,.3,0),'metal')
    tube([(-.32,.3,2.0),(-.32,.3,3.4)],.045,'copper');tube([(.12,.3,2.0),(.12,.3,3.4)],.045,'copper');valve((-.32,.3,2.45),.05,axis='z',h='blue',k=1.1);cyl((-.32,.3,2.05),(-.32,.3,2.12),.06,'blue');cyl((.12,.3,2.05),(.12,.3,2.12),.06,'red')
    box(-.28,.08,-.32,-.14,.42,.72,'dark',.03);cyl((-.1,-.4,.6),(-.1,-.3,.6),.08,'red',.012);tube([(-1.2,.6,.0),(-1.2,.6,.5),(-.9,-.2,.5),(-.28,-.22,.5)],.03,'dark',.1);box(-.3,.1,-.17,-.12,.17,.34,'metal',.01)
    tube([(.34,.3,1.75),(.45,.3,1.75),(.45,.3,.35)],.03,'copper',.05)
    ball((.2,-.45,.005),1,'water',(.75,.42,.012))
    view((.4,.3,1.36),4.25,az=-12,el=10)
    label((-.32,.16,2.45),(30,130),'Cold water\nvalve',bold=True,sub='Close second');label((-.02,-.4,.6),(800,560),'Heat source first',bold=True,sub='Gas: turn it down\nElectric: breaker off,\nonly if you stay dry');label((.12,.3,2.6),(760,150),'Hot water out')
def inwall():
    for x in(-1.6,-.55,.5,1.55): box(x,x+.09,.0,.25,0,2.4,'wood')
    box(-1.6,1.64,0,.25,2.4,2.5,'wood');box(-1.6,1.64,0,.25,0,.09,'wood');box(-1.6,1.64,.25,.29,0,2.5,'siding');box(-1.7,1.75,-1.0,.29,-.08,0,'floorw',0)
    for x0,w in((-1.5,0),(-.45,1),(.6,0)):
        batt(x0+.02,x0+.92,.02,.23,2.05 if w else .1,2.39);w and batt(x0+.02,x0+.92,.02,.23,.1,2.06,'insulw')
    box(-1.6,-.32,-.05,0,.0,2.5,'drywall');box(.3,1.64,-.05,0,0,2.5,'drywall');box(-.32,.3,-.05,0,.0,.55,'drywall') if False else None
    box(-1.62,-.32,-.075,-.05,0,.2,'plastic');box(.3,1.66,-.075,-.05,0,.2,'plastic')
    tube([(-.05,-.04,2.42),(-.05,-.04,.1)],.035,'copper');box(-.13,.03,-.09,.0,1.86,1.9,'red')
    for z in(1.65,1.35,1.0,.6): drop((-.05,-.1,z),.045)
    ball((-.72,-.052,1.0),1,'stain',(.22,.004,.26))
    for x in(-1,1): ball((x*.62,-.077,.08),1,'stain',(.45,.004,.1))
    ball((0,-.35,.004),1,'water',(.95,.33,.008))
    view((0,0,1.32),4.5,az=-14,el=13)
    label((-.05,-.08,1.88),(620,80),'Leak in the wall',bold=True);label((-.76,-.06,1.05),(40,80),'The stain you see');label((.15,-.0,1.1),(880,300),'Wet insulation\nbehind it');label((.5,-.4,.01),(560,850),'Wet baseboard and floor')
def hardwood():
    def boards(z,mode):
        n=5;w=.5
        for i in range(n):
            x=-1.25+i*w;pts=[];top=[];lift=0
            for k in range(13):
                t=k/12;u=2*t-1;c=.07*u*u if mode==1 else 0
                b=.36*math.exp(-(((x+w*t)/.52)**2)) if mode==2 else 0
                pts.append((x+.004+(w-.008)*t,z+c*.8+b));top.append((x+.004+(w-.008)*t,z+.12+c+b))
            prism(pts+top[::-1],0,1.3,tex(f'fl{i%3}','oak_veneer_01',1.1+.1*(i%3),val=(1.35,1.15,1.5)[i%3],sat=1.15,bump=.2,rough=.35,coat=.3),.004)
        box(-1.27,1.27,0,1.3,z-.09,z-.002,'ply');
        for x in(-1.1,0,1.0): box(x,x+.12,0,1.3,z-.35,z-.09,'wood')
    boards(1.55,0);boards(.35,1);boards(-.95,2)
    view((.62,.4,.45),5.0,az=-12,el=16)
    note((800,190),'Flat',bold=True,sub='A dry floor');note((800,460),'Cupping',bold=True,sub='Edges rise higher\nthan the middle');note((800,740),'Buckling',bold=True,sub='Boards lift off\nthe subfloor')
def twowin():
    box(-3,3,.0,.06,-2,2.5,'paint',0)
    for x in(-1.45,.25): win(x,x+1.2,-.1,1.35,-.08);box(x-.08,x+1.28,-.2,.0,-.17,-.1,'plastic')
    random.seed(4)
    for i in range(230): r=.008+random.random()*.014;ball((-1.4+random.random()*1.1,-.045,-.04+random.random()*1.33),r,'dew',(1,.35,1.15))
    for i in range(6): x=-1.35+i*.19+random.random()*.05;z=.3+random.random()*.8;tube([(x,-.05,z),(x,-.05,z-.3)],.006,'dew')
    tube([(1.38,-.1,1.3),(1.42,-.1,.6),(1.42,-.16,-.05),(1.42,-.21,-.12)],.018,'waterv',.05);ball((1.2,-.003,-.36),1,'stain',(.34,.004,.2));drop((1.3,-.03,-.34),.03);drop((1.42,-.1,.95),.035)
    view((0,0,.3),3.6,az=-8,el=6)
    note((60,760),'Condensation',bold=True,sub='Beads on the inside of the\nglass. Wipes away.');note((660,760),'Leak',bold=True,sub='At the frame, or a stain\nbelow, after rain')
def rainwin():
    D=1.3
    def wall(z0,z1):
        box(-.32,-.28,0,D,z0,z1,'siding');box(-.28,-.25,0,D,z0,z1,'ply');box(.0,.04,0,D,z0,z1,'drywall');batt(-.24,-.01,0.03,D-.02,z0+.02,z1-.02)
        n=max(1,round((z1-z0)/.17))
        for i in range(n): z=z0+i*(z1-z0)/n;prism([(-.37,z),(-.32,z),(-.32,z+(z1-z0)/n+.02),(-.335,z+(z1-z0)/n+.02)],0,D,'siding',.002)
    wall(1.35,2.05);wall(-1.1,0);box(-.25,0,0,D,1.35,1.52,'wood');box(-.25,0,0,D,-.12,0,'wood')
    box(-.3,-.06,0,D,1.24,1.34,'plastic');box(-.3,-.06,0,D,0,.1,'plastic');box(-.2,-.17,0,D,.1,1.24,mat('pane2','#a9c4d2',.05,coat=1),0);box(-.24,-.13,0,D,.62,.7,'plastic');box(-.4,-.28,0,D,-.02,.04,'plastic');box(.0,.2,0,D,-.03,.02,'wood')
    prism([(-.31,1.5),(-.29,1.5),(-.29,1.37),(-.5,1.29),(-.5,1.32),(-.31,1.4)],0,D,'red',0)
    random.seed(7)
    for i in range(46): x=-1.7+random.random()*1.15;z=-.9+random.random()*2.8;y=random.random()*D;tube([(x,y,z),(x+.05,y,z-.16)],.007,'waterv')
    tube([(-.36,-.03,1.62),(-.28,-.03,1.47),(-.17,-.03,1.42),(-.06,-.03,1.4)],.02,'waterv',.08);tube([(-.34,-.03,.02),(-.12,-.03,-.06),(-.03,-.03,-.3)],.02,'waterv',.05);ball((.043,.35,-.5),1,'stain',(.004,.3,.4));drop((-.02,-.04,-.95),.035)
    view((.3,.3,.48),3.7,az=24,el=10)
    label((-.45,-.01,1.34),(620,90),'Flashing above',bold=True,sub='Missing, loose, or\nput in wrong');label((-.06,-.0,1.28),(700,330),'Caulk at the frame',bold=True,sub='Split or pulled away');label((-.33,-.01,.0),(700,560),'Drain openings',bold=True,sub='Plugged with dirt,\npaint, or caulk')
def stickdoor():
    box(-2.6,-.72,.0,.12,-.0,2.9,'paint',0);box(.72,2.9,.0,.12,0,2.9,'paint',0);box(-.72,.72,0,.12,2.22,2.9,'paint',0);box(-2.6,2.9,-1.2,.12,-.08,0,'floorw',0);box(-.72,.72,.5,.55,0,2.3,mat('beyond','#8d8f8c',1),0)
    box(-.84,-.68,-.04,.12,0,2.26,'plastic');box(.68,.84,-.04,.12,0,2.26,'plastic');box(-.84,.84,-.04,.12,2.2,2.36,'plastic')
    t=.022;o=[]
    W_=1.31
    d=box(-W_/2,W_/2,-.02,.05,.02,2.17,'cream',.008);o.append(d)
    for a,b in((.12,.95),(1.12,2.02)):
        for x0,x1 in((-.52,-.06),(.06,.52)): o.append(box(x0,x1,-.035,-.01,a,b,'cream',.02))
    o.append(ball((.55,-.09,1.05),.05,'brass'))
    bpy.context.view_layer.update();e=bpy.data.objects.new('e',None);bpy.context.collection.objects.link(e)
    for q in o:q.parent=e
    e.rotation_euler=(0,t,0);e.location=(.0,0,.01)
    for z in(.3,1.85): box(-.72,-.62,-.05,-.02,z-.11,z+.11,'brass');cyl((-.67,-.07,z-.12),(-.67,-.07,z+.12),.022,'brass')
    for z in(1.78,1.86,1.93): cyl((-.7,-.075,z),(-.7,-.05,z),.012,'red')
    box(.4,.7,-.05,-.03,2.12,2.17,'red');box(.625,.665,-.05,-.03,.35,.95,'orange')
    view((.45,0,1.25),4.2,az=-6,el=5)
    label((.62,-.05,2.14),(840,130),'Top corner rubs',bold=True,sub='Look for shiny\npaint');label((-.68,-.07,1.85),(30,260),'Loose\nhinges',bold=True,sub='Tighten the\nscrews first');label((.65,-.05,.65),(840,560),'Swollen edge',bold=True,sub='Sand it, then seal\nthe bare wood')
def cracks():
    def room(x):
        box(x-1.3,x+1.3,1,1.06,0,2.2,'paint',0);box(x-1.3,x+1.3,0,1.06,2.2,2.26,'drywall');box(x-1.36,x-1.3,0,1.06,0,2.26,'siding')
    room(-1.5);room(1.5)
    y=.985
    def dr(x,r=0):
        box(x-.5,x+.5,.95,1.0,0,1.6,'plastic');d=box(x-.42,x+.42,.92,.98,.02,1.53,'cream',.01,rot=(0,r,0));ball((x+.32,.89,.75),.04,'brass')
    dr(-1.9);dr(1.15,.06);box(-2.8,-.2,0,1.06,-.1,0,'floorw',0);prism([(.2,.0),(2.8,-.3),(2.8,-.42),(.2,-.12)],0,1.06,'floorw',0);box(2.0,2.8,1,1.06,-.35,0,'paint',0)
    tube([(-1.4,y,1.6),(-1.22,y,1.78),(-1.18,y,1.9),(-1.02,y,2.03)],.007,'dark');tube([(-.65,y,.2),(-.64,y,.8),(-.66,y,1.4),(-.65,y,2.1)],.007,'dark');tube([(-2.6,y,2.17),(-1.6,y,2.175)],.007,'dark')
    tube([(1.66,y,1.6),(1.8,y,1.76),(1.88,y,1.7),(2.05,y,1.92),(2.14,y,1.88),(2.4,y,2.18)],.026,'red');tube([(2.2,y,.0),(2.12,y,.4),(2.3,y,.7),(2.2,y,1.05),(2.34,y,1.35)],.026,'red')
    view((0,0,.86),6.2,az=0,el=7)
    note((60,90),'Usually harmless',bold=True);note((660,90),'Call a pro',bold=True);note((60,755),'Thin and not growing:\nat a seam, the ceiling\nline, or a door corner');note((660,755),'Wide, growing, or\nuneven, with sticking\ndoors or sloping floors')
def breaker():
    box(-2,2,.0,.1,-.66,.76,'steel',.03);box(-1.88,1.88,-.03,.02,-.56,.66,mat('panel','#5d6266',.5,.3),.02)
    for i,x in enumerate((-1.2,0,1.2)):
        box(x-.5,x+.5,-.2,-.02,-.36,.36,'black',.03);box(x-.4,x+.4,-.215,-.19,-.17,.17,mat('slot','#0f0e0d',.6),.02)
        hx=(.24,.04,-.24)[i];o=box(x+hx-.12,x+hx+.12,-.42,-.2,-.14,.14,'red' if i==1 else 'plastic',.03)
        cyl((x-.44,-.21,-.29),(x-.44,-.19,-.29),.02,'steel');cyl((x+.44,-.21,-.29),(x+.44,-.19,-.29),.02,'steel')
    arrow((.85,-.5,-.0),(1.55,-.5,.0),'blue',.03)
    view((0,0,-.02),4.15,az=0,el=8)
    for x,a,b in((252,'On','Handle fully\nat ON'),(600,'Tripped','In the middle,\nor fully at OFF'),(948,'To reset','Push fully to OFF,\nthen to ON')): note((x,95),a,an='middle',bold=True);note((x,715),'',an='middle',sub=b)
    note((600,860),'Reset it once. If it trips again, call an electrician.',an='middle')
    LAB.extend([dict(xy=[x+d,382],t='',an='middle',b=False,s=t,w=1) for x in(252,600,948) for d,t in((-95,'OFF'),(98,'ON'))])
def gfci():
    box(-3,3,.1,.15,-2.5,2.5,'paint',0);box(-1.75,-.45,.03,.1,-1.05,1.05,'plastic',.03);box(-1.45,-.75,-.02,.05,-.75,.75,'plastic',.03)
    for z in(.45,-.45):
        for x,h in((-1.24,.11),(-.96,.085)): box(x-.014,x+.014,-.026,.0,z-h/2+.04,z+h/2+.04,'black',0)
        cyl((-1.1,-.026,z-.1),(-1.1,.0,z-.1),.045,'black',0)
    box(-1.38,-1.12,-.05,.0,-.09,.09,'black',.015);box(-1.08,-.82,-.05,.0,-.09,.09,'red',.015);cyl((-.8,-.03,.2),(-.8,0,.2),.02,mat('led','#3fbf3f',.4,emit=3))
    for z in(.93,-.93): cyl((-1.1,.02,z),(-1.1,.04,z),.035,'steel')
    view((.12,0,.0),3.9,az=-10,el=6)
    label((-1.25,-.05,.0),(40,90),'TEST');label((-.95,-.05,-.02),(480,90),'RESET')
    for i,(a,b) in enumerate((('1  Plug in a lamp','Turn it on'),('2  Press TEST','The light should go out'),('3  Press RESET','It should come back on'))): note((620,270+i*160),a,bold=True,sub=b)
    note((620,760),'It doesn’t? Call an\nelectrician.')
def alarms():
    hw=2.4;D=1.8;house(hw,D,(0,1.5,3.0),1.15,base=1.45)
    ground([(-3.3,-hw),(hw,3.3)],D,-.2,1.2)
    for x in(-.75,.75): box(x-.05,x+.05,0,D,1.5,2.9,'cream')
    for x in(-1.6,1.6): bed(x,.55,1.5,1.0,1.15,k=.85)
    prop('Sofa_01',-1.4,1.2,0,w=1.35);prop('potted_plant_01',-.35,1.5,0,h=.6);box(.65,1.2,1.2,1.75,0,.65,'cream');box(.6,1.22,1.15,1.8,.65,.7,'stone');prop('electric_stove',1.5,1.45,0,h=.7);box(1.78,2.2,1.2,1.75,0,.65,'cream');box(1.76,2.24,1.15,1.8,.65,.7,'stone');prop('brass_pan_01',1.5,1.35,.7,w=.34);lathe([(0,.1),(.3,.1),(.31,1.0),(0,1.03)],(1.6,1.1,-1.5),'plastic')
    s=lambda x,z:(cyl((x,.12,z-.15),(x,.12,z),.19,'red',.03))
    for x,z in((-1.6,2.9),(0.12,2.9),(1.6,2.9),(-.3,1.4),(-.3,-.1)): s(x,z)
    for x,z in((-.35,2.5),(.35,.95),(.35,-.55)): box(x-.15,x+.15,1.62,1.79,z-.12,z+.12,'blue',.03)
    view((-1.35,0,1.2),9.4,az=-8,el=5)
    LAB.extend([dict(dot='#c62f1d',xy=[30,80],t='Smoke alarm',an='start',b=True,s=None),dict(dot='#2f6fd0',xy=[30,330],t='CO alarm',an='start',b=True,s=None)])
    note((30,155),'',sub='Every bedroom,\noutside them, and\nevery level');note((30,405),'',sub='Every level, and\noutside bedrooms')
def spaceheater():
    box(-3,3,1.6,1.66,0,3,'paint',0);box(-3,3,-1.8,1.6,-.08,0,'floorw',0);o=cyl((0,.2,.0),(0,.2,.012),1.45,mat('zone','#f2b9a4',.8),0);tube([(1.45*math.cos(a),.2+1.45*math.sin(a),.015) for a in [i*math.pi/40 for i in range(80)]],.018,'red',cyclic=True)
    box(-.32,.32,.05,.35,.1,.8,'plastic',.05);box(-.26,.26,.03,.08,.2,.72,'dark',.02)
    for i in range(5): cyl((-.23,.02,.27+i*.095),(.23,.02,.27+i*.095),.017,'hot',0)
    for x in(-.25,.25): box(x-.04,x+.04,.0,.42,0,.1,'dark')
    tube([(.2,.35,.18),(.35,.9,.02),(.5,1.45,.02),(.5,1.56,.3)],.015,'dark',.2);box(.42,.58,1.57,1.6,.22,.46,'plastic')
    for i in range(9): cyl((-2.7+i*.11,1.42+.05*(i%2),.05),(-2.7+i*.11,1.42+.05*(i%2),2.5),.085,'linen',0)
    cyl((-2.95,1.45,2.52),(-1.6,1.45,2.52),.025,'dark');win(-2.6,-1.8,1.0,2.2,1.54)
    bed(2.38,-.6,0,1.2,2.1,k=1.15);picture(2.35,1.58,1.5,.8);prop('wicker_basket_01',-2.35,.55,0,w=.6)
    view((0,.2,.95),6.0,az=0,el=24)
    note((600,790),'Keep 3 feet clear all around',an='middle',bold=True);note((600,850),'Plug into the wall, never an extension cord',an='middle');label((.5,1.57,.4),(690,130),'Wall outlet')
def dryer():
    box(-2.6,1.0,1.1,1.16,0,2.4,'paint',0);box(-2.6,1.0,-.5,1.1,-.08,0,'ftile',0)
    box(1.0,1.06,-.1,1.1,0,2.4,'drywall');batt(1.07,1.19,-.08,1.08,.02,2.38);box(1.2,1.26,-.1,1.1,0,2.4,'siding');ground([(1.26,2.7)],1.1,-.05,.4,-.5)
    box(-2.0,-.65,-.3,.75,.03,1.4,'plastic',.04);cyl((-1.32,-.33,.72),(-1.32,-.29,.72),.42,'metal',.01);cyl((-1.32,-.35,.72),(-1.32,-.31,.72),.34,'cream',.02);box(-1.65,-1.0,-.05,.35,1.4,1.43,mat('lint','#8b95a5',1,bump=(60,1)),.01);box(-1.55,-1.1,-.02,-.0,1.43,1.62,'metal',.01)
    tube([(-.65,.4,.3),(-.2,.4,.3),(-.2,.4,1.5),(1.45,.4,1.5)],.13,'metal',.24)
    for x in(.1,.45,.8): cyl((x,.4,1.5),(x+.02,.4,1.5),.137,'steel',0)
    box(1.26,1.42,.18,.62,1.28,1.72,'plastic',.03);o=box(1.42,1.46,.2,.6,1.2,1.62,'plastic',.01,rot=(0,-.5,0))
    random.seed(3)
    for i in range(26): ball((1.55+random.random()*.4,.3+random.random()*.2,1.4-random.random()*.35),.03,'lint' if 0 else M['lint'])
    arrow((.0,-.02,1.86),(.8,-.02,1.86),'heat',.025);
    prop('wicker_basket_01',-2.0+.35,.42,1.43,w=.42)
    view((-.0,.2,1.0),5.4,az=-10,el=12)
    num((-1.32,-.1,1.75),1);num((-.2,.2,1.78),2);num((1.9,.2,1.65),3)
    note((40,70),'Lint collects here:',bold=True);note((40,755),'1  Filter: clean every load');note((40,815),'2  Bends in the duct');note((700,815),'3  Outdoor flap');note((40,875),'')
def downspout():
    for s,x in((0,-1.75),(1,1.25)):
        box(x-1.0,x-.8,0,1.3,-1.4,0,'concrete');box(x-1.0,x-.82,0,1.3,0,1.7,'siding')
        for i in range(10): box(x-.82,x-.79,0,1.3,.02+i*.17,.17+i*.17,'siding',.006)
        g=[(x-.8,0),(x+1.35,-.0 if not s else -.32),(x+1.35,-1.4),(x-.8,-1.4)];prism(g,0,1.3,'soil');g=[(x-.8,.0),(x+1.35,0 if not s else -.32),(x+1.35,.05 if not s else -.27),(x-.8,.05)];prism(g,0,1.3,'grass');lawn(x-.76,x+1.32,.03,1.27,lambda a,b:.05-(0 if not s else .32*(a-x+.8)/2.15),330,.05)
        y=.12
        if not s:
            tube([(x-.7,y,1.75),(x-.7,y,.22),(x-.52,y,.12)],.07,'plastic',.1);prism([(x-.8,.04),(x-.25,.04),(x-.42,-.75),(x-.8,-1.25)],-.02,0.0,mat('wetsoil','#35506e',.5,noise=(6,.25,'#263b54'),bump=(14,.9)),0)
            for a in(-.68,-.52): arrow((x+a,-.06,-.1),(x+a-.03,-.06,-.75),'waterv',.022)
            for z in(-.5,-.9): drop((x-1.05,-.02,z),.05)
        else:
            tube([(x-.7,y,1.75),(x-.7,y,.25),(x+.8,y,-.08)],.07,'plastic',.12);arrow((x+.9,y,-.1),(x+1.3,y,-.2),'waterv',.025)
            tube([(x-.8,-.05,-.52),(x+.8,-.05,-.52)],.016,'snow')
            for q in(-.8,.8): tube([(x+q,-.05,-.4),(x+q,-.05,-.64)],.016,'snow')
            LAB.append(dict(p=(x+.0,-.05,-.75),center=1,xy=[0,0],t='5 feet or more',an='middle',b=True,s=None))
    view((-.15,0,.2),6.2,az=-6,el=10)
    note((60,850),'Water at the foundation',bold=True);note((680,850),'Water carried away',bold=True)
def powder():
    box(-2.4,-.0,0,1.5,-1.3,1.05,mat('wsoil','#5a4433',.8,noise=(6,.25,'#3f3024'),bump=(14,.9)),.01);box(-2.4,0,0,1.5,1.05,1.12,'grass');lawn(-2.38,-.03,.03,1.47,1.12,600)
    bl=mat('cmu','#aaa59d',.95,brick=('#9f9a92','#c9c4bb',.55,.28,.012));box(0,.42,0,1.5,-1.3,1.45,bl);box(0,2.4,0,1.5,-1.42,-1.3,'concrete');box(-.02,.44,0,1.5,1.45,1.6,'wood')
    random.seed(5)
    for i in range(420): y=random.random()*1.5;z=-1.28+abs(random.gauss(0,.45));ball((.425,y,min(z,.9)),.018+random.random()*.035,'snow',(.35,1,1))
    for i in range(60): ball((.5+random.random()*.3,random.random()*1.5,-1.29),.03,'snow',(1,1,.3))
    for z in(-.75,-.1,.5): arrow((-.7,-.05,z),(.36,-.05,z),'waterv',.03)
    for i in range(9): drop((-2.2+random.random()*1.4,-.02,-1.0+random.random()*1.7),.045)
    for z in(-.45,.2): tube([(.6,-.03,z),(.75,-.03,z+.06),(.9,-.03,z-.02),(1.05,-.03,z+.05)],.014,'waterv',.05)
    view((.35,0,.25),5.5,az=26,el=12)
    note((40,70),'Wet soil',bold=True);label((.1,-.05,.5),(480,70),'Water moves through',);label((.9,-.03,.2),(850,300),'It evaporates');label((.45,.5,-.7),(850,560),'White salts\nstay behind',bold=True)
def sewer():
    house(1.5,1.8,(0,1.4),.95,base=1.35);ground([(-2.2,-1.5),(1.5,5.0)],1.8,-.05,3.0);
    for x0,x1 in((-1.5,1.5),): box(x0,x1,0,1.8,-3.05,-1.45,'soil',.01)
    ball((-.6,.4,-1.33),1,mat('sew','#6b5636',.2,coat=.6),(.75,.38,.03));cyl((-.6,.3,-1.35),(-.6,.3,-1.32),.12,'dark')
    y=-.06;tube([(-.6,y,-1.38),(-.6,y,-1.95),(4.1,y,-2.45)],.1,'pvc',.15);tube([(.9,y,.9),(.9,y,-2.0)],.08,'pvc');ball((2.6,y-.08,-2.29),.17,'red');lathe([(.0,0),(.0,0)],(0,0,0),'red')
    cyl((4.2,-.25,-2.5),(4.2,1.7,-2.5),.36,'concrete',.02);cyl((4.2,-.262,-2.5),(4.2,-.24,-2.5),.27,'dark',0);box(3.3,5.0,-.05,1.8,-.03,.02,'dark')
    arrow((-.6,-.12,-1.75),(-.6,-.12,-1.1),'orange',.035);wc(.4,1.0,0,.8)
    view((1.4,0,-.4),8.2,az=-8,el=9)
    label((-.6,-.1,-1.3),(30,800),'Lowest drain\nbacks up first',bold=True);label((2.6,-.2,-2.29),(500,800),'Your line',bold=True,sub='The owner’s plumber');label((4.2,-.26,-2.5),(880,210),'Street main',bold=True,sub='The utility')
def mold10():
    box(-3,3.2,.5,.56,0,3,'paint',0);box(-3,3.2,-1.2,.5,-.08,0,'floorw',0);box(-3,3.2,.46,.5,0,.16,'plastic')
    box(-2.2,-1.15,.42,.5,0,2.35,'plastic');door(-2.12,-1.23,.02,2.27,.4)
    ball((.2,.499,.75),1,'moldp',(.57,.004,.57))
    y=.47;x0,x1,z0,z1=-.32,.72,.22,1.28
    for p,q in(((x0,z1+.12),(x1,z1+.12)),((x1+.12,z0),(x1+.12,z1))): tube([(p[0],y,p[1]),(q[0],y,q[1])],.012,'red');
    for x in(x0,x1): tube([(x,y,z1+.05),(x,y,z1+.19)],.012,'red')
    for z in(z0,z1): tube([(x1+.05,y,z),(x1+.19,y,z)],.012,'red')
    LAB.append(dict(p=(.2,y,z1+.22),center=1,xy=[0,0],t='3 feet',an='middle',b=True,s=None));LAB.append(dict(p=(x1+.5,y,.78),center=1,xy=[0,0],t='3 feet',an='middle',b=True,s=None))
    view((.35,0,1.0),5.4,az=0,el=6)
    prop('side_table_01',2.5,.1,0,h=.6);prop('potted_plant_02',2.5,.1,.6,h=.5);None
    note((840,130),'Smaller',bold=True,sub='Often a job you\ncan do yourself');note((840,380),'Larger',bold=True,sub='Call a pro');note((40,860),'Sewage or hidden mold: call a pro at any size')
def closet():
    for x,gap in((-1.6,0),(1.6,.42)):
        box(x-1.2,x+1.2,1.35,1.5,0,2.1,'siding');box(x-1.2,x+1.2,1.3,1.35,0,2.1,'drywall');box(x-1.26,x-1.2,0,1.5,0,2.1,'cream');box(x+1.2,x+1.26,0,1.5,0,2.1,'cream');box(x-1.2,x+1.2,0,1.5,-.08,0,'floorw',0)
        cyl((x-1.2,.75,1.85),(x+1.2,.75,1.85),.025,'metal')
        for i in range(6): clothes(x-.95+i*.17,.75,1.83,[.8,.7,.85,.72,.78,.68][i],[mat('c1','#5d7391',1),'fabric','linen',mat('c2','#8d5a4b',1),mat('c3','#c9b58f',1),mat('c4','#4d4f55',1)][i])
        y1=1.29-gap
        for a,b,h in((-1.0,-.35,.55),(-.3,.3,.45),(.35,1.0,.6)): prop('cardboard_box_01',x+(a+b)/2,y1-.3,0,w=b-a)
        if not gap:
            ball((x,1.298,.62),1,'moldp',(1.12,.004,.62))
        else:
            for q in(.12,.48,.84): arrow((x+q,1.12,.3),(x+q,1.12,1.02),'airflow',.022)
    view((0,.5,.95),6.4,az=0,el=30)
    note((60,90),'Tight to the cold wall',bold=True);note((670,90),'A gap for air',bold=True);note((60,790),'',sub='Damp air sits still and\ncondenses on the wall');note((670,790),'',sub='Air and heat reach the\nwall, so it dries')

def sweatline():
    D=2.0;hw=2.2;slope(-hw-.45,-.1,0,2.25,0,D);slope(hw+.45,-.1,0,2.25,0,D)
    for y in(0,.66,1.32,1.93): box(-hw,hw,y,y+.07,0,.18,'woodx')
    for y in(.1,.76,1.42): batt(-hw+.1,hw-.1,y,y+.5,.0,.16)
    box(-hw,hw,0,D,-.07,0,'drywall');box(-hw,hw,D,D+.1,-1.95,-.07,'paint',0);box(-hw,hw,0,D,-2.03,-1.95,'floorw')
    for s in(-1,1): box(min(s*hw,s*(hw+.14)),max(s*hw,s*(hw+.14)),0,D,-2.03,0,'siding')
    box(-1.45,-.45,.35,1.0,.24,.82,'steel',.03);box(-1.38,-.95,.33,.36,.31,.75,'metal',.01);box(-.88,-.52,.33,.36,.31,.75,'metal',.01)
    for x in(-1.3,-.6): box(x-.05,x+.05,.35,1.0,.17,.25,'wood')
    tube([(-.47,.7,.6),(.25,.7,.6),(.9,.7,.6),(.9,.7,.1)],.16,'metal',.25)
    tube([(-.5,.3,.42),(-.3,.0,.42),(1.55,-.03,.35),(2.27,-.03,.32),(2.27,-.03,-1.7)],.045,'pvc',.09)
    random.seed(4)
    for i in range(34): x=-.2+i*.052;ball((x,-.05+random.uniform(-.03,.0),.40-(x+.3)*.038-.03+random.uniform(-.02,.02)),random.uniform(.013,.022),'waterv')
    for z in(.24,.08): drop((.35,-.05,z),.035)
    box(-.05,.75,-.006,.05,-.074,.004,mat('wetedge','#b48a4e',.9,noise=(5,.3,'#8f6630')),.015);stain(-.2,.9,.0,.95,-.076)
    prop('Sofa_01',-.9,1.35,-1.95,w=1.6);prop('potted_plant_01',.35,1.6,-1.95,h=.7);picture(-.9,1.96,-1.1,.6)
    view((0,0,.05),6.5,az=-8,el=-7)
    label((-.95,.33,.6),(40,90),'Air handler\nin the attic');label((1.1,-.06,.38),(800,90),'Cold drain pipe\ncollects water',bold=True)
    label((.35,.3,-.08),(560,640),'Stain shows\nup below',bold=True)
def foundcracks():
    bl=mat('cmub','#b9b3aa',.95,noise=(9,.3,'#a59f96'),bump=(45,.35));mo=mat('cmum','#8b857c',1)
    bw,bh,n,rows=.5,.25,3,8
    def wall(x0,bow=0):
        off=lambda r: -bow*math.sin(math.pi*min(1,max(0,(r+.5)/rows)))
        for r in range(rows):
            y=off(r);z=r*bh;xs=[x0+(i-.5*(r%2))*bw for i in range(n+2)]
            for a in xs:
                l,h=max(a,x0),min(a+bw,x0+n*bw)
                if h-l>.02: box(l+.008*(l>x0),h-.008*(h<x0+n*bw),y,y+.3,z+.008,z+bh-.008,bl,.008)
            box(x0+.004,x0+n*bw-.004,y+.012,y+.29,z-.004,z+bh+.004,mo,0)
        box(x0-.0,x0+n*bw,-.0,.3,rows*bh,rows*bh+.1,'wood');box(x0-.08,x0+n*bw+.08,-.75,.42,-.14,-.01,'concrete')
        return off
    A,B,C=-2.6,-.75,1.1
    wall(A);wall(B);o=wall(C,.27)
    tube([(A+.7,-.012,1.98),(A+.72,-.012,1.7),(A+.69,-.012,1.4),(A+.73,-.012,1.1),(A+.71,-.012,.85)],.009,'dark')
    x,y,pts=B+.25,-.012,[(B+.25,-.012,.25)]
    for r in range(1,6): pts+=[(x,y,(r+1)*bh),(x+.25,y,(r+1)*bh)];x+=.25
    tube(pts,.022,'red')
    yb=o(3.5)-.006;tube([(C-.01,yb,1.0),(C+1.51,yb,1.0),(C+1.51,.05,1.0)],.024,'red')
    view((.0,0,.72),6.0,az=16,el=9)
    for x,h,t in((45,'Thin, still','Common.\nMeasure it\nand watch it'),(440,'Stair steps','The soil may\nbe moving.\nCall a pro'),(815,'Level, mid-wall','The wall may\nbe bowing in.\nCall a pro')): note((x,90),h,bold=True);note((x,735),t)
def oneweak():
    D=1.0;box(-1.15,1.2,D-.04,D,0,2.75,'paint',0);box(1.2,2.75,D-.04,D,0,2.75,'concrete',0)
    for i in range(6):
        for j in range(10):
            box(1.21+i*.257,1.21+(i+1)*.257-.008,D-.075,D-.04,.02+j*.272,.02+(j+1)*.272-.008,'tile',.005)
    box(-1.0,-.95,0,D-.04,0,1.2,'cream');box(.95,1.0,0,D-.04,0,1.2,'cream');box(-1.0,1.0,0,D-.04,0,.06,'cream')
    for a,b in((-1.05,-.5),(.5,1.05)): box(a,b,-.04,D-.04,1.2,1.27,'stone',.01)
    box(-.5,.5,.8,D-.04,1.2,1.27,'stone',.01)
    box(-.5,-.465,0,.8,.9,1.275,'porcelain',.01);box(.465,.5,0,.8,.9,1.275,'porcelain',.01);box(-.5,.5,.765,.8,.9,1.275,'porcelain',.01);box(-.5,.5,0,.8,.88,.92,'porcelain',.01)
    fx=.2;cyl((-.25,.87,1.27),(-.25,.87,1.31),.07,'chrome');tube([(-.25,.87,1.29),(-.25,.87,2.1),(fx,.45,2.1),(fx,.45,1.93)],.042,'chrome',.2);tube([(-.3,.87,1.4),(-.46,.84,1.47)],.018,'chrome')
    cyl((fx,.45,1.68),(fx,.45,1.79),.065,'red',.01);cyl((fx,.45,1.79),(fx,.45,1.82),.045,'steel',.004)
    for x,c in((-.55,'blue'),(.55,'orange')):
        cyl((x,D-.04,.4),(x,.72,.4),.022,'chrome');cyl((x,D-.05,.4),(x,D-.07,.4),.06,'chrome');ball((x,.7,.4),.05,'chrome');cyl((x,.7,.4),(x,.56,.4),.016,'chrome');ball((x,.55,.4),.07,'red',(1.5,.4,.85));tube([(x,.7,.44),(x,.78,.66),(x*.8,.87,.85),(x*.14-.2,.88,1.22)],.02,c,.12)
    tube([(0,.4,.9),(0,.4,.42),(0,.95,.42)],.05,'pvc',.12);cyl((0,.4,.8),(0,.4,.9),.08,'pvc')
    tube([(1.98,.93,2.38),(1.98,.55,2.42),(1.98,.38,2.28)],.03,'chrome',.12);cyl((1.98,.93,2.38),(1.98,.9,2.38),.075,'chrome')
    a=Vector((1.98,.4,2.3));d=Vector((0,-.8,-.6));q=lambda t:a+d*t
    cyl(q(0),q(.16),.05,'chrome',r2=.19);cyl(q(.16),q(.2),.195,'chrome',.01);cyl(q(.2),q(.21),.165,'plastic',0)
    u=Vector((1,0,0));w=d.cross(u).normalized()
    for r,k in((.05,6),(.095,11),(.14,16)):
        for i in range(k): t=2*math.pi*i/k;g=q(.212)+u*r*math.cos(t)+w*r*math.sin(t);ball(g,.011,'red' if (i*5+k)%7<4 else 'dark')
    cyl((1.98,.93,.98),(1.98,.88,.98),.12,'chrome',.01);tube([(1.98,.88,.98),(1.98,.82,.98),(1.98,.81,.86)],.02,'chrome',.03)
    view((.8,.4,1.32),4.35,az=-8,el=7)
    label((fx+.06,.42,1.735),(560,372),'Faucet screen',bold=True,sub='Unscrews from the tip')
    label((.62,.52,.4),(770,700),'Small valves',bold=True,sub='Should be fully open')
    label((1.84,.25,2.2),(330,100),'Showerhead holes',bold=True,sub='Minerals block them')
def costspread():
    def room(x0,x1,late):
        box(x0,x1,.95,1.01,0,2.0,'paint',0);box(x0,x1,0,1.01,-.06,0,'ftile' if not late else 'floorw',0);box(x0,x1,0,1.01,-.12,-.06,'ply',0)
        for x in(x0+.02,(x0+x1)/2-.04,x1-.1): box(x,x+.08,0,.95,-.32,-.12,'woodx',.004)
        box(x0,x1,0,1.01,2.0,2.05,'drywall',0);box(x0,x1,0,1.01,2.28,2.33,'ply',0)
        for x in(x0+.02,(x0+x1)/2-.04,x1-.1): box(x,x+.08,0,.95,2.05,2.28,'woodx',.004)
        box(x0,x1,.93,.95,0,.14,'plastic')
        for x in(x0-.05,x1): box(x,x+.05,0,1.01,-.32,2.33,'cream',0)
    A,B,C,E=-2.35,-.2,.2,2.35
    room(A,B,0);room(C,E,1)
    batt(C+.12,(C+E)/2-.06,.05,.9,2.07,2.26,'insulw');batt((C+E)/2+.06,E-.12,.05,.9,2.07,2.26,'insulw');batt(A+.12,(A+B)/2-.06,.05,.9,2.07,2.26);batt((A+B)/2+.06,B-.12,.05,.9,2.07,2.26)
    wc((A+B)/2-.45,.36,0,.95)
    ball(((A+B)/2+.12,.3,.004),1,'water',(.34,.2,.008))
    ball((C+1.1,.45,1.996),1,'stain',(.85,.42,.004))
    ball((C+1.2,.946,1.72),1,'stain',(.8,.004,.55));ball((C+1.1,.946,.2),1,'stain',(1.0,.004,.3))
    ball((C+1.05,.4,.004),1,'water',(.95,.36,.008))
    for x,z in((C+.75,1.75),(C+.95,1.4),(C+.8,1.0),(C+1.3,1.7),(C+1.2,1.15),(C+1.38,.75),(C+.72,.55)): drop((x,.35,z),.04)
    prop('side_table_01',C+.32,.7,0,h=.5)
    view((0,.3,1.1),5.6,az=0,el=8)
    note((300,62),'Smaller job',an='middle',bold=True,sub='Clean water, found fast');note((900,62),'Bigger job',an='middle',bold=True,sub='Several layers got wet')
    note((300,855),'One hard floor',an='middle')
    note((868,855),'Ceiling, insulation, wall, floor',an='middle')
def ceilingbulge():
    def room(x0,x1):
        box(x0,x1,.95,1.01,0,2.0,'paint',0);box(x0,x1,0,1.01,-.08,0,'floorw',0)
        box(x0,x1,0,1.01,2.0,2.05,'drywall',0);box(x0,x1,.93,.95,0,.14,'plastic')
        for x in(x0+.02,(x0+x1)/2-.04,x1-.1): box(x,x+.08,0,.95,2.05,2.3,'woodx',.004)
        for x in(x0-.05,x1): box(x,x+.05,0,1.01,-.08,2.3,'cream',0)
    A,B,C,E=-2.35,-.2,.2,2.35
    room(A,B);room(C,E);q=(A+B)/2;w=(C+E)/2
    batt(A+.12,q-.06,.05,.9,2.07,2.26);batt(q+.06,B-.12,.05,.9,2.07,2.26);batt(C+.12,w-.06,.05,.9,2.07,2.26,'insulw');batt(w+.06,E-.12,.05,.9,2.07,2.26,'insulw')
    ball((q,.45,1.994),1,'stain',(.4,.3,.004))
    for z in(1.72,1.25,.8): drop((q,.45,z),.045)
    lathe([(0,.02),(.17,.02),(.23,.42),(.245,.42),(.245,.45),(.215,.45),(.16,.05),(0,.05)],(q,.45,0),mat('pail','#aab4ba',.45,coat=.3));ball((q,.45,.33),1,'water',(.19,.19,.01))
    ball((w-.1,.5,2.0),1,tex('wetceil','painted_plaster_wall',1.5,flat='#d9bd8e',bump=.15,rough=.7),(.78,.42,.3))
    for x,z in((w-.1,1.5),(w-.3,1.3),(w+.08,1.05),(w-.16,.7)): drop((x,.45,z),.045)
    ball((w-.1,.45,.004),1,'water',(.6,.3,.01))
    cyl((E-.28,.5,2.0),(E-.28,.5,1.96),.1,'chrome');ball((E-.28,.5,1.93),.13,'plastic',(1,1,.7))
    view((0,.3,1.1),5.4,az=0,el=-9)
    note((300,62),'Flat, slow drip',an='middle',bold=True);note((900,62),'Bulging or sagging',an='middle',bold=True)
    note((300,800),'Bucket under the drip',an='middle',sub='Then call a roofer');note((900,800),'Keep everyone out',an='middle',sub='It can fall. Call a pro')
def showervalve():
    random.seed(3)
    for i in range(9):
        for j in range(8):
            x=-1.3+i*.29;z=-.1+j*.29
            if 2<=i<=6 and 2<=j<=5: continue
            box(x,x+.282,0,.04,z,z+.282,'tile',.005)
    box(-1.3,1.31,.04,.1,-.1,.48,'drywall',0);box(-1.3,1.31,.04,.1,1.64,2.22,'drywall',0);box(-1.3,-.72,.04,.1,.48,1.64,'drywall',0);box(.73,1.31,.04,.1,.48,1.64,'drywall',0)
    for x in(-.98,.86): box(x,x+.1,.1,.42,-.1,2.22,'wood')
    box(-1.3,1.31,.42,.46,-.1,2.22,'backw',0)
    zc=1.06;y=.2
    tube([(-.5,y,-.1),(-.5,y,zc),(-.12,y,zc)],.05,'orange',.1);tube([(.5,y,-.1),(.5,y,zc),(.12,y,zc)],.05,'blue',.1);tube([(0,y,zc),(0,y,2.22)],.045,'copper')
    cyl((-.2,y,zc),(.2,y,zc),.085,'brass',.01);cyl((0,y+.08,zc),(0,y-.16,zc),.15,'brass',.01)
    cyl((0,y-.16,zc),(0,-.42,zc),.085,'pvc',.01);cyl((0,-.42,zc),(0,-.62,zc),.035,'steel')
    tube([(.125*math.cos(a),-.34,zc+.125*math.sin(a)) for a in [i*math.pi/24 for i in range(48)]],.035,'red',cyclic=True);box(-.03,.03,-.39,-.29,zc+.13,zc+.24,'red',.01)
    cyl((0,-1.15,zc),(0,-1.3,zc),.12,'chrome',.02);tube([(0,-1.24,zc),(.0,-1.3,zc-.1),(0,-1.36,zc-.36)],.032,'chrome',.05)
    view((-.05,-.3,1.05),3.5,az=-38,el=12)
    label((-.5,.15,.62),(30,690),'Hot pipe',bold=True);label((.5,.15,.62),(470,850),'Cold pipe',bold=True)
    label((0,-.08,zc+.08),(40,90),'Cartridge',bold=True,sub='Mixes hot and cold');label((0,-.36,zc+.2),(740,90),'Limit stop',bold=True,sub='Caps the heat');label((0,-1.3,zc-.3),(930,800),'Handle',bold=True)
def heatersediment():
    def half(prof,c,ma):
        """Closed outline [(radius,z)] spun half a turn behind the cut, with both cut faces closed."""
        k=len(prof);n=40;v=[(c[0]+r*math.cos(math.pi*i/n),c[1]+r*math.sin(math.pi*i/n),c[2]+z) for i in range(n+1) for r,z in prof]
        f=[(i*k+t,(i+1)*k+t,(i+1)*k+(t+1)%k,i*k+(t+1)%k) for i in range(n) for t in range(k)]+[tuple(range(k)),tuple(range(n*k+k-1,n*k-1,-1))]
        me=bpy.data.meshes.new('h');me.from_pydata(v,[],f);me.update();o=bpy.data.objects.new('h',me);bpy.context.collection.objects.link(o);me.materials.append(m(ma));return o
    box(-3,3,1.0,1.05,-.5,4,'backw',0);box(-3,3,-1.5,1.0,-.06,0,'concrete',0)
    c=(0,.25,0);y=.25
    half([(.5,.0),(.58,.0),(.58,1.98),(.5,2.06),(.1,2.1),(.1,2.0),(.47,1.97),(.5,1.93)],c,'plastic')
    half([(.5,.1),(.5,.14),(0,.14),(0,.1)],c,'metal');half([(.5,.44),(.5,.5),(0,.5),(0,.44)],c,'metal')
    half([(.495,.72),(.495,1.94),(.46,1.975),(.1,2.005),(.1,.72)],c,mat('tankw','#7db4ea',.25,coat=.5))
    half([(.495,.5),(.495,.74),(.4,.69),(.3,.75),(.2,.7),(.1,.74),(.1,.5)],c,mat('scale','#c9a877',.95,noise=(14,.35,'#8f6c40'),bump=(30,1)))
    random.seed(4)
    for i in range(70):
        x=random.choice((-1,1))*(.13+random.random()*.34);ball((x,y-.004,.53+random.random()*.19),.014+random.random()*.018,mat('grit','#e6d3b0',.95,bump=(30,1)),(1,.6,.8))
    half([(.1,.5),(.1,2.35),(.075,2.35),(.075,.5)],c,'steel');cyl((0,y,2.1),(0,y,3.4),.1,'steel')
    cyl((-.3,y-.02,.2),(.3,y-.02,.2),.035,'dark')
    for i in range(7):
        x=-.27+i*.09;lathe([(0,0),(.026,.03),(.03,.065),(.016,.12),(0,.17)],(x,y-.03,.23),'flameb',n=20)
    tube([(-.33,y+.15,2.0),(-.33,y+.15,3.4)],.045,'copper');tube([(.33,y+.15,2.0),(.33,y+.15,3.4)],.045,'copper')
    cyl((-.33,y+.15,2.05),(-.33,y+.15,2.14),.06,'blue');cyl((.33,y+.15,2.05),(.33,y+.15,2.14),.06,'red')
    cyl((.56,y,.62),(.72,y,.62),.045,'brass');cyl((.72,y,.62),(.78,y,.62),.06,'brass',.008,v=6);cyl((.66,y,.62),(.66,y-.1,.62),.02,'brass');ball((.66,y-.12,.62),.05,'green',(1.3,.5,1))
    cyl((.56,y,1.72),(.7,y,1.72),.045,'brass');cyl((.67,y,1.66),(.67,y,1.86),.04,'brass');box(.62,.82,y-.02,y+.02,1.86,1.885,'steel');tube([(.67,y,1.68),(.67,y,1.5),(.67,y+.22,1.3),(.67,y+.22,.12)],.03,'copper',.08)
    view((.15,.25,1.22),3.75,az=-10,el=8)
    label((-.3,y-.03,.63),(30,400),'Mineral\nbuildup',bold=True,sub='Settles at\nthe bottom\nof the tank');label((.14,y-.04,.3),(800,800),'Burner heats\nfrom below',bold=True);label((.72,y-.1,.62),(860,620),'Drain valve',bold=True);label((.67,y-.04,1.8),(850,250),'Relief valve',bold=True,sub='Never plug it')
def paintpeel():
    def wall(x):
        box(x-1.3,x+1.3,1.0,1.06,0,2.2,'paint',0);box(x-1.3,x+1.3,0,1.06,-.08,0,'floorw',0);box(x-1.3,x+1.3,.97,1.0,0,.15,'plastic')
    a,b=-1.55,1.55
    wall(a);wall(b)
    random.seed(8)
    ball((a+.05,.998,1.25),1,'stain',(.85,.004,.72))
    wet=tex('wetpaint','painted_plaster_wall',1.5,flat='#cdb48d',bump=.2,rough=.55)
    for i in range(46):
        q=random.random()*6.28;r=random.random()**.6;ball((a+.05+.72*r*math.cos(q),1.0,1.28+.56*r*math.sin(q)),.035+random.random()**2*.12,wet,(1,.3,.9+random.random()*.3))
    for x,z in((-.3,.72),(.02,.55),(.34,.68)): drop((a+.05+x,.965,z),.035)
    old=tex('oldcoat','painted_plaster_wall',1.5,flat='#b08d5f',bump=.25,rough=.9)
    def patch(cx,cz,r,seed):
        random.seed(seed);n=13;pts=[]
        for i in range(n):
            q=2*math.pi*i/n;k=r*(.8+random.random()*.38);pts.append((cx+k*1.15*math.cos(q),cz+k*math.sin(q)))
        prism(pts,.992,1.0,old,0)
        for i in range(n):
            if random.random()<.38: continue
            (x0,z0),(x1,z1)=pts[i],pts[(i+1)%n];nx,nz=cx-(x0+x1)/2,cz-(z0+z1)/2;l=math.hypot(nx,nz);nx/=l;nz/=l;w=r*(.22+random.random()*.24)
            v=[];K=6
            for j in range(K+1):
                t=j/K;u=w*math.sin(t*1.5);d=w*(1-math.cos(t*1.5))*1.1;s=1.04-.22*t*t
                for e in(-1,1): mx=(x0+x1)/2+e*s*(x1-x0)/2;mz=(z0+z1)/2+e*s*(z1-z0)/2;v.append((mx+nx*u,.988-d,mz+nz*u))
            me=bpy.data.meshes.new('f');me.from_pydata(v,[],[(2*j,2*j+1,2*j+3,2*j+2) for j in range(K)]);o=bpy.data.objects.new('f',me);bpy.context.collection.objects.link(o);me.materials.append(m('paint'));g=o.modifiers.new('s','SOLIDIFY');g.thickness=.008
    patch(b-.3,1.45,.42,3);patch(b+.5,.95,.3,5);patch(b+.55,1.72,.17,9)
    random.seed(2)
    for i in range(11): box(0,.09+random.random()*.07,0,.07,0,.006,'paint',0,rot=(random.random()*.3,random.random()*.3,random.random()*3)).location=(b-.7+random.random()*1.5,.55+random.random()*.3,.03)
    view((0,.5,1.0),6.4,az=0,el=10)
    note((60,90),'Water behind it',bold=True);note((665,90),'Old paint letting go',bold=True);note((60,770),'',sub='Bubbles with a stain\nor a damp, soft wall');note((665,770),'',sub='Dry flakes, no stain,\nolder coat underneath')
S = {
    'why-a-water-heater-pops': heatersediment,
    'paint-bubbles-or-dry-flakes': paintpeel,
    'ceiling-leak-drip-or-bulge': ceilingbulge,
    'what-is-behind-a-shower-handle': showervalve,
    'how-an-ice-dam-forms': ice_dam,
    'toilet-parts-that-leak': toilet,
    'shut-off-valve-open-closed': handles,
    'water-line-into-the-house': water_line,
    'where-pipes-freeze': freeze,
    'why-frost-forms-in-an-attic': frost,
    'snow-load-warning-signs': snowload,
    'why-a-roof-leak-shows-up-far-away': travel,
    'roof-check-from-the-ground': ground_check,
    'roof-flashing-at-a-chimney-and-vent': flashing,
    'why-a-flat-roof-leak-travels': flatroof,
    'what-leaks-above-a-ceiling-stain': bath,
    'how-water-gets-behind-shower-tile': shower,
    'under-the-kitchen-sink': sink,
    'garbage-disposal-reset-and-hex-socket': disposal,
    'where-a-dishwasher-leaks': dishwasher,
    'washing-machine-valves-and-hoses': washer,
    'water-heater-shut-offs': heater,
    'how-water-spreads-inside-a-wall': inwall,
    'hardwood-cupping-and-buckling': hardwood,
    'window-condensation-or-leak': twowin,
    'where-rain-gets-in-at-a-window': rainwin,
    'where-a-sticking-door-rubs': stickdoor,
    'harmless-cracks-and-warning-signs': cracks,
    'how-a-tripped-breaker-looks': breaker,
    'how-to-test-a-gfci-outlet': gfci,
    'why-an-attic-ac-drain-pipe-drips': sweatline,
    'where-smoke-and-co-alarms-go': alarms,
    'space-heater-three-foot-rule': spaceheater,
    'dryer-vent-from-dryer-to-outside': dryer,
    'downspout-extension': downspout,
    'why-white-powder-forms-on-a-basement-wall': powder,
    'sewer-lateral-and-street-main': sewer,
    'ten-square-feet-of-mold': mold10,
    'why-a-closet-wall-gets-moldy': closet,
    'foundation-cracks-what-they-mean': foundcracks,
    'one-weak-faucet-or-shower-where-to-look': oneweak,
    'why-one-leak-costs-more-than-another': costspread,
}
