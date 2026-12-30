"""Small objects for the step cards (objects/*.webp). See README.md."""
from props import *
import kit
V=lambda c=(0,0,.5),w=1.9,az=-24,el=16: view(c,w*1.12,az=az,el=el)
def valve_(): cyl((-.9,0,.5),(.9,0,.5),.13,'copper');valve((0,0,.5),.13,wheel=True,k=2.2);V((0,0,.62),1.9,el=24)
def wetout():
    box(-.42,.42,.0,.07,.15,1.25,'plastic',.04)
    for z in(.93,.47):
        for x in(-.1,.1): box(x-.018,x+.018,-.012,.0,z,z+.14,'black',0)
        cyl((0,-.012,z-.07),(0,0,z-.07),.04,'black',0)
    ball((0,-.35,.0),1,'water',(.85,.42,.025));
    for p in((-.25,-.1,.35),(.3,-.1,.75),(.22,-.1,.2)): drop(p,.05)
    V((0,-.1,.55),1.9)
def camera():
    prop('Camera_01',0,0,0,w=1.75,rot=0);V((0,0,.45),2.0)
def phone():
    box(-.4,.4,-.05,.05,.0,1.5,'black',.07);box(-.36,.36,-.062,-.04,.05,1.45,'screen',.05)
    for r in range(4):
        for c in range(3): cyl((-.2+c*.2,-.08,.98-r*.19),(-.2+c*.2,-.055,.98-r*.19),.07,'plastic',.01)
    cyl((0,-.085,.2),(0,-.055,.2),.1,'green',.01) ;box(-.25,.25,-.075,-.055,1.18,1.3,'pane',.01);V((0,0,.75),2.1)
def exitd():
    box(-1.0,-.55,.0,.12,0,1.75,'paint',0);box(.45,1.0,.0,.12,0,1.75,'paint',0);box(-.55,.45,0,.12,1.55,1.75,'paint',0);box(-.62,-.52,-.03,.14,0,1.6,'plastic');box(.42,.52,-.03,.14,0,1.6,'plastic');box(-.62,.52,-.03,.14,1.5,1.62,'plastic')
    box(-.52,.42,.1,1.4,-.03,.0,'grass');box(-1.0,1.0,-.9,.1,-.05,0,'floorw',0);d=box(-.52,-.47,-.88,-.0,.01,1.5,'blue',.01);ball((-.44,-.78,.75),.045,'brass')
    arrow((-.05,-.75,.06),(-.05,.75,.06),'orange',.05);V((0,-.1,.78),2.7,az=22,el=20)
def switch():
    box(-.42,.42,0,.06,.1,1.3,'plastic',.04);box(-.15,.15,-.02,.02,.42,.98,'cream',.02);box(-.09,.09,-.16,.02,.66,.8,'plastic',.03,rot=(-.5,0,0))
    for z in(.24,1.16): cyl((0,-.02,z),(0,.0,z),.035,'steel',.005)
    tube([(.75*math.cos(a),-.2,.7+.75*math.sin(a)) for a in [i*math.pi/36 for i in range(72)]],.055,'red',cyclic=True);tube([(-.53,-.2,1.23),(.53,-.2,.17)],.055,'red');V((0,0,.7),2.05,az=-14,el=8)
def clock():
    prop('alarm_clock_01',0,0,0,h=1.5,drop_mat='Glass');V((0,0,.75),1.9,az=-20,el=8)
def _house(ro='shingle',body='siding',d=True):
    box(-.7,.7,0,1.1,0,.8,body,.01)
    prism([(-.7,.8),(.7,.8),(0,1.38)],0.0,1.1,body,0);[slope(s*.9,.72,0,1.47,-.1,1.2,raf=False) for s in(-1,1)] if ro=='shingle' else [prism([(s*.86,.7),(0,1.41),(0,1.49),(s*.92,.73)],-.1,1.2,ro,.01) for s in(-1,1)]
    if d: box(-.17,.17,-.03,.02,0,.52,'blue',.01);ball((.11,-.05,.26),.025,'brass');win(-.62,-.24,.26,.66,-.07,mull=False);win(.24,.62,.26,.66,-.07,mull=False)
def house_(): _house();lawn(-.98,.98,-.38,1.28,0,700,.05);box(-1.0,1.0,-.4,1.3,-.06,0,'grass');V((0,.3,.65),2.4,el=18)
def firehouse():
    _house();box(-1.0,1.0,-.4,1.3,-.06,0,'grass');lawn(-.98,.98,-.38,1.28,0,700,.05)
    for x in(-.42,.42): ball((x,-.05,.68),1,'soot',(.17,.012,.14))
    for x,s in((-.42,1),(.42,1.1),(.3,.7)): drop((x,-.12,.42),.1*s,'flame')
    for i,(x,z,r) in enumerate(((-.3,1.55,.16),(-.15,1.72,.2),(.1,1.86,.24))): ball((x,.4,z),r,'dark')
    V((0,.3,.95),3.0,el=18)
def receipt():
    X=[-.42+i*.07 for i in range(13)];prism([(-.42,1.45)]+[(x,.0 if i%2 else .06) for i,x in enumerate(X)]+[(.42,1.45)],-.01,.01,'paper',0)
    for i in range(6): box(-.3,(.05,.12,-.02,.1,.02,.08)[i],-.018,-.008,1.1-i*.14,1.14-i*.14,'dark',0);box(.2,.32,-.018,-.008,1.1-i*.14,1.14-i*.14,'dark',0)
    box(-.3,.32,-.018,-.008,1.25,1.33,'blue',0);box(-.3,.32,-.018,-.008,.22,.29,'red',0);V((0,0,.75),2.1)
def doc():
    prop('clipboard',0,.02,.77,w=1.12,tilt=(90,0));box(-.42,.42,-.07,-.05,.08,1.22,'paper',.004)
    for i in range(5): box(-.34,-.22,-.085,-.07,.98-i*.18,1.08-i*.18,'green' if i<3 else 'cream',.005);box(-.13,(.33,.23,.3,.18,.28)[i],-.08,-.07,1.01-i*.18,1.05-i*.18,'dark',0)
    V((0,0,.77),2.0)
def _p(x,y,k,ma): lathe([(0,0),(.24*k,0),(.25*k,.05*k),(.17*k,.3*k),(.1*k,.72*k),(.12*k,.78*k),(0,.8*k)],(x,y,0),ma);ball((x,y,.95*k),.19*k,ma)
def people(): _p(-.5,.1,1,'blue');_p(.45,.15,1.05,'amber');_p(-.02,-.2,.68,'red');V((0,0,.55),1.9)
def cone():
    box(-.45,.45,-.45,.45,0,.07,'orange',.03);lathe([(.33,.07),(.06,1.15),(0,1.15)],(0,0,0),'orange');lathe([(.268,.31),(.2,.54)],(0,0,0),'paper');lathe([(.158,.71),(.11,.88)],(0,0,0),'paper');V((0,0,.55),1.9)
def wrench():
    prop('pipe_wrench',0,0,0,h=1.7,tilt=(0,38));V((.5,0,.68),1.9,el=10)
def alarm():
    cyl((0,.05,.6),(0,-.12,.6),.6,'plastic',.05);cyl((0,-.1,.6),(0,-.2,.6),.42,'plastic',.05)
    for i in range(16): a=i*math.pi/8;tube([(.3*math.cos(a),-.205,.6+.3*math.sin(a)),(.38*math.cos(a),-.2,.6+.38*math.sin(a))],.014,'dark')
    cyl((0,-.23,.6),(0,-.19,.6),.12,'cream',.01);ball((.2,-.2,.44),.03,'hot');V((0,0,.6),1.75,az=-22,el=8)
def gutter():
    prism([(-.9,.75),(.9,.75),(.9,.8),(-.9,.8)],.2,.9,'ply');
    for i in range(3): box(-.95,.95,.1+i*.22,.45+i*.22,.82+i*.09,.85+i*.09,'shingle' if i%2 else 'shingle2',.004)
    box(-.95,.95,-.2,.12,.42,.46,'plastic',.01);box(-.95,.95,-.22,-.18,.42,.72,'plastic',.01);box(-.95,.95,.1,.14,.42,.78,'plastic',.01);cyl((.7,-.04,.45),(.7,-.04,-.15),.09,'plastic')
    random.seed(4)
    for i in range(38): ball((random.uniform(-.85,.85),random.uniform(-.17,.08),.68+random.random()*.09),.1,['leaf','orange','amber'][i%3],(1,.65,.14),(random.random(),random.random(),random.random()*3))
    V((0,0,.5),2.4,el=30)
def snowh():
    _house('snow');prism([(-.95,.7),(0,1.47),(0,1.66),(-.98,.86)],-.12,1.22,'snow',.05);prism([(.95,.7),(0,1.47),(0,1.66),(.98,.86)],-.12,1.22,'snow',.05);box(-1.05,1.05,-.45,1.3,-.08,.03,'snow',.04)
    for i in range(9): x=-.92+i*.1;cyl((x,-.1,.78+max(0,(x+.92))*.8),(x,-.1,.6+max(0,(x+.92))*.8),.022,'ice',0,r2=.002)
    V((0,.3,.7),2.5,el=16)
def thermo():
    cyl((0,.05,.6),(0,-.06,.6),.62,'steel',.03);cyl((0,-.05,.6),(0,-.1,.6),.52,'black',.03);tube([(.44*math.cos(a),-.11,.6+.44*math.sin(a)) for a in [-.6+i*.12 for i in range(26)]],.024,'hot')
    LAB.append(1);LAB.pop()
    c=bpy.data.curves.new('f','FONT');c.body='70';c.size=.48;c.align_x='CENTER';c.extrude=.004;o=bpy.data.objects.new('f',c);bpy.context.collection.objects.link(o);o.location=(0,-.115,.44);o.rotation_euler=(math.pi/2,0,0);c.materials.append(mat('txt','#ffffff',.5,emit=1.5));V((0,0,.6),1.8,az=-18,el=8)
def filt():
    box(-.65,.65,-.1,.1,.0,1.3,'card',.01);box(-.56,.56,-.115,.115,.09,1.21,'dark',0)
    for i in range(20): x=-.55+i*.0565;prism([(x,.1),(x+.05,.1),(x+.05,1.2),(x,1.2)],-.14 if i%2 else -.12,-.1,mat('flt','#c9c6bf',1,noise=(6,.3,'#8d8981')) if i>7 else 'paper',0)
    V((0,0,.65),1.95,az=-28)
def brk():
    box(-.32,.32,-.2,.2,.0,1.3,'black',.04);box(-.16,.16,-.215,-.1,.38,.95,mat('slot','#0f0e0d',.6),.02);box(-.11,.11,-.38,-.2,.58,.76,'red',.03);V((0,0,.65),1.95,az=-28)
def lamp():
    prop('desk_lamp_arm_01',0,0,0,h=1.6);V((0,0,.8),2.0,el=8)
def gf():
    box(-.42,.42,0,.07,.0,1.3,'plastic',.04);box(-.24,.24,-.03,.02,.15,1.15,'plastic',.03)
    for z in(.93,.28):
        for x in(-.09,.09): box(x-.013,x+.013,-.036,.0,z,z+.12,'black',0)
        cyl((0,-.036,z-.05),(0,0,z-.05),.035,'black',0)
    box(-.17,-.01,-.06,0,.58,.7,'black',.015);box(.01,.17,-.06,0,.58,.7,'red',.015);V((0,0,.65),1.9)
def unplug():
    box(-.62,.02,0,.07,.0,1.1,'plastic',.04);box(-.5,-.1,-.03,.02,.12,.98,'plastic',.03)
    for z in(.76,.3):
        for x in(-.39,-.21): box(x-.014,x+.014,-.036,.0,z-.06,z+.08,'black',0)
        cyl((-.3,-.036,z-.12),(-.3,0,z-.12),.035,'black',0)
    y=-.62;box(.2,.56,y-.3,y,.36,.7,'black',.06)
    for x in(.29,.47): box(x-.014,x+.014,y,y+.2,.48,.62,'brass',.003)
    cyl((.38,y,.42),(.38,y+.22,.42),.03,'brass');tube([(.38,y-.28,.53),(.38,y-.5,.5),(.44,y-.5,.12),(.5,y-.4,-.1)],.045,'black',.2);arrow((.38,-.12,.86),(.38,-.72,.86),'blue',.03);V((.0,-.3,.5),2.05,az=-35,el=16)
def _pan(lidz,dx,fire):
    lathe([(0,.0),(.5,.0),(.6,.2),(.57,.2),(.48,.03),(0,.03)],(-.1,0,.1),'black');tube([(.48,0,.27),(1.05,0,.36)],.05,'black')
    cyl((-.1,0,.0),(-.1,0,.05),.62,'dark',.02);tube([(-.1+.4*math.cos(a),.4*math.sin(a),.07) for a in [i*math.pi/20 for i in range(40)]],.03,'dark',cyclic=True)
    if fire:
        for x,y,s in((-.35,.0,1),(-.15,.1,1.4),(.05,-.05,1.1),(.2,.05,.8)): drop((x,y,.25),.12*s,'flame')
    lathe([(.61,0),(.6,.05),(.4,.14),(0,.19)],(-.1+dx,0,.1+lidz),'steel');lathe([(0,.19),(.05,.19),(.05,.24),(.1,.26),(.1,.31),(0,.32)],(-.1+dx,0,.1+lidz),'black')
def panlid(): _pan(.62,-.42,True);arrow((-.75,-.62,.72),(.1,-.62,.42),'blue',.035);V((0,0,.5),2.2,el=20)
def panok(): _pan(.21,0,False);V((.1,0,.3),1.95,el=22)
def knob():
    box(-.9,.9,.0,.1,.1,1.1,'steel',.03);cyl((0,-.0,.58),(0,-.24,.58),.34,'black',.05);box(-.05,.05,-.3,-.2,.3,.86,'plastic',.02);tube([(.5*math.sin(a),-.05,.58+.5*math.cos(a)) for a in [1.9-i*.1 for i in range(18)]],.03,'red');a=.2;arrow((.5*math.sin(.28),-.05,.58+.5*math.cos(.28)),(.0,-.05,1.09),'red',.03);V((0,0,.6),1.95,az=-14,el=8)
def mag():
    box(-.75,.35,.12,.17,.0,1.3,'paper',.01)
    for i in range(6): box(-.6,(.15,.0,.2,-.1,.1,-.2)[i],.105,.125,1.08-i*.17,1.13-i*.17,'dark',0)
    tube([(.15+.34*math.cos(a),-.1,.65+.34*math.sin(a)) for a in [i*math.pi/24 for i in range(48)]],.045,'steel',cyclic=True);cyl((.15,-.1,.65),(.15,-.09,.65),.32,mat('lens','#cfe4f0',.05,alpha=.35,coat=1),0);tube([(.4,-.1,.4),(.78,-.1,.02)],.06,'red');V((0,0,.62),1.9,az=-12,el=8)
def _wh():
    lathe([(0,.08),(.36,.08),(.38,.1),(.38,1.3),(.35,1.36),(0,1.39)],(0,0,0),'plastic')
    for x,c in((-.16,'blue'),(.16,'red')): cyl((x,0,1.35),(x,0,1.7),.04,'copper');cyl((x,0,1.38),(x,0,1.44),.055,c)
    for a in(.8,2.4,3.9,5.5): cyl((.3*math.cos(a),.3*math.sin(a),0),(.3*math.cos(a),.3*math.sin(a),.09),.03,'dark')
def whe():
    _wh();box(-.13,.13,-.42,-.33,.3,.6,'steel',.02);box(-.13,.13,-.42,-.33,.85,1.15,'steel',.02);B=[(.62,1.05),(.82,1.05),(.74,.82),(.9,.82),(.6,.4),(.68,.7),(.53,.7)];prism(B,-.1,-.02,'amber',.01);V((.15,0,.82),2.3)
def whg():
    _wh();box(-.14,.14,-.5,-.34,.38,.62,'dark',.02);cyl((0,-.56,.52),(0,-.49,.52),.07,'red',.01);tube([(-.8,-.1,.0),(-.8,-.1,.45),(-.14,-.42,.45)],.03,'dark',.08);box(-.17,.17,-.41,-.36,.1,.27,'black',.01)
    for x,s in((-.09,.8),(0,1.1),(.09,.8)): drop((x,-.44,.13),.035*s,'flameb')
    V((-.05,0,.82),2.3)
def burst():
    cyl((-.95,0,.8),(-.06,0,.8),.13,'copper');cyl((.08,0,.8),(.95,0,.8),.13,'copper');random.seed(2);ball((0,0,.8),.12,'water')
    for i in range(34): a=random.uniform(-2.7,-.4);r=random.uniform(.2,.75);drop((r*math.cos(a),random.uniform(-.2,.1),.8+r*math.sin(a)*.9),.045)
    ball((0,0,.0),1,'water',(.8,.4,.03));V((0,0,.5),2.0,el=14)
def sewb():
    box(-.9,.9,-.6,.6,-.08,0,'ftile',0);ball((0,0,.01),1,mat('sew','#6b5636',.2,coat=.6),(.66,.42,.05));cyl((0,0,.04),(0,0,.075),.2,'steel',.01)
    for i in range(6): a=i*math.pi/3;cyl((.11*math.cos(a),.11*math.sin(a),.07),(.11*math.cos(a),.11*math.sin(a),.08),.028,'black',0)
    arrow((0,-.02,.1),(0,-.02,.75),'orange',.045);V((0,0,.25),2.0,el=28)
def flood(): _house();box(-1.1,1.1,-.6,1.4,-.1,.24,'water',.02);V((0,.3,.65),2.5,el=18)
def wornroof():
    _house(d=False);prism([(-.9,.76),(-.05,1.47),(-.05,1.49),(-.92,.77)],-.09,1.19,'soot',0)
    win(-.35,.35,.25,.62,-.07);V((0,.4,.8),2.3,az=-42,el=26)
    random.seed(9)
    for i in range(11):
        t=random.random();y=random.uniform(-.05,1.0);x=-.88+.75*t;z=.80+.82*(x+.88)+.03;box(x-.11,x+.11,y-.12,y+.12,z-.012,z+.012,'ply' if i%3 else 'rust',.002,rot=(0,-.69,random.uniform(-.1,.1)))
def storm():
    _house()
    for x,z,r in((-.55,2.0,.26),(-.2,2.12,.34),(.22,2.1,.32),(.55,1.98,.24),(0,1.95,.3)): ball((x,.3,z),r,mat('cloud','#8c939b',1,sss=.1))
    prism([(.12,1.8),(.3,1.8),(.2,1.62),(.34,1.62),(.02,1.28),(.12,1.52),(.0,1.52)],-.16,-.1,'amber',.01);random.seed(3)
    for i in range(18): ball((random.uniform(-.8,.8),random.uniform(-.2,0),random.uniform(1.0,1.7)),.03,'snow')
    V((0,.3,1.15),3.2,el=12)
def coins():
    for x,n in((-.5,3),(0,6),(.5,9)):
        for i in range(n): cyl((x+.012*(i%3-1),.01*(i%2),i*.1),(x+.012*(i%3-1),.01*(i%2),i*.1+.085),.21,'brass',.015)
    V((0,0,.42),1.8,el=20)
def openwin():
    box(-1,1,.0,.08,0,1.6,'paint',0);box(-.55,.55,-.01,.09,.35,1.35,'pane',0);win(-.6,.6,.3,1.4,-.05,mull=False)
    box(-.55,.55,-.09,-.03,.8,.86,'plastic',.01);box(-.55,.55,-.09,-.03,1.28,1.34,'plastic',.01)
    for z in(.45,.6): arrow((-.35,-.3,z),(.4,-.3,z),'airflow',.03)
    V((0,0,.8),2.1,az=-16,el=8)
def soot1():
    box(-1,1,.0,.08,0,1.6,'paint',0);ball((.0,-.002,1.45),1,mat('smud','#8f8a83',1,noise=(5,.3,'#b5b2aa')),(.85,.006,.4));o=box(-.3,.25,-.12,-.01,.45,.75,mat('spg','#e9c24a',.95,bump=(50,.8)),.05,rot=(0,.25,0));V((0,0,.8),2.1,az=-16,el=8)
def soot2():
    box(-1,1,.0,.08,0,1.6,'soot',0);box(-1,1,-.7,.08,-.06,0,'soot',0);win(-.4,.4,.5,1.2,-.05)
    for x,w in((-.7,.3),(.45,.35)): box(x-w/2,x+w/2,-.5,-.15,0,.32+w,'soot',.05)
    random.seed(3)
    for i in range(24): box((x:=random.uniform(-.9,.9)),x+.16,(y:=random.uniform(-.65,-.2)),y+.07,0,.05,'black',.01,rot=(0,0,random.random()*3))
    V((0,0,.7),2.2,az=-20,el=14)
def furn():
    box(-.45,.45,-.35,.35,.0,1.45,'steel',.03);box(-.38,.38,-.38,-.33,.75,1.38,mat('fpan','#8f979d',.4,.5),.01);box(-.38,.38,-.38,-.33,.08,.7,mat('fpan','#8f979d',.4,.5),.01)
    for i in range(5): box(-.25,.25,-.395,-.37,1.0+i*.055,1.025+i*.055,'black',0)
    cyl((0,0,1.45),(0,0,1.85),.13,'metal');box(-.2,.2,-.39,-.37,.2,.42,'black',.01)
    for x in(-.12,-.04,.04,.12): drop((x,-.4,.23),.03,'flameb')
    V((0,0,.88),2.3)
def smoky():
    furn();random.seed(6)
    for i in range(16): ball((.42+random.random()*.35,-.45+random.random()*.2,.7+i*.075),.09+i*.006,mat('smk','#55524f',1,alpha=.55))
    V((.1,0,1.0),2.7)
def suit(c,b):
    def f(): _p(0,.1,1.15,c);box(.32,.78,-.1,.02,.0,.38,b,.03);tube([(.45,-.04,.38),(.45,-.04,.47),(.65,-.04,.47),(.65,-.04,.38)],.02,'dark',.03);V((.18,0,.62),1.95,el=10)
    return f
S={f.__name__.strip('_'):f for f in(valve_,wetout,camera,phone,exitd,switch,clock,house_,firehouse,receipt,doc,people,cone,wrench,alarm,gutter,snowh,thermo,filt,brk,lamp,gf,unplug,panlid,panok,knob,mag,whe,whg,burst,sewb,flood,wornroof,storm,coins,openwin,soot1,soot2,furn,smoky)}
S['adjc']=suit('dark','rust');S['adjp']=suit('blue','card')
def openroom():
    box(-1.2,1.2,1.0,1.06,0,1.6,'paint',0);box(-1.26,-1.2,0,1.06,0,1.6,'cream',0);box(-1.26,1.2,0,1.06,-.06,0,'floorw',0);win(.15,.95,.65,1.35,.95);prop('Sofa_01',-.45,.6,0,w=1.3);prop('side_table_01',.65,.65,0,h=.4);prop('potted_plant_02',.65,.65,.4,h=.4);V((0,.4,.68),2.75,az=24,el=20)
S['openroom']=openroom
def drywork():
    for x in(-1.1,-.4,.3,1.0): box(x,x+.1,.0,.2,0,1.6,'wood')
    box(-1.1,1.1,0,.2,-.0,.09,'wood');box(-1.1,1.1,.2,.24,0,1.6,'siding',0);box(-1.12,1.12,-.05,0,.72,1.6,'drywall',.004);box(-1.2,1.2,-1.0,.24,-.07,0,'concrete',0)
    c=(.28,-.55,.36);cyl((c[0],c[1]-.17,c[2]),(c[0],c[1]+.17,c[2]),.33,'blue',.04);box(-.32,.28,-.72,-.38,.04,.3,'blue',.03);box(-.34,-.3,-.69,-.41,.07,.27,'black',.005)
    cyl((c[0],c[1]-.185,c[2]),(c[0],c[1]-.16,c[2]),.2,'black',.005)
    for r in(.07,.13,.19): tube([(c[0]+r*math.cos(a),c[1]-.19,c[2]+r*math.sin(a)) for a in [i*math.pi/20 for i in range(40)]],.01,'steel',cyclic=True)
    for y in(-.62,-.48): arrow((-.42,y,.17),(-.95,y,.17),'airflow',.025)
    V((0,-.2,.68),2.6,az=-16,el=14)
def moldw():
    box(-1,1,.0,.08,0,1.6,'paint',0);box(-1,1,-.03,0,0,.16,'plastic');box(-1,1,-.8,.08,-.06,0,'floorw',0);ball((.05,-.004,.72),1,'moldp',(.62,.004,.55));V((0,-.1,.75),2.2,az=-16,el=10)
S['drywork']=drywork;S['moldw']=moldw
