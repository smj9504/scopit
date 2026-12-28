"""Small Blender kit for cutaway drawings: X right, Z up, Y away from the camera. Units: meters-ish."""
import bpy, math, json, random
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
import assets
from assets import prop, scatter, tint
W,H=1200,900
def hexc(h,a=1):
    h=h.lstrip('#');c=[int(h[i:i+2],16)/255 for i in(0,2,4)]
    return tuple((x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4) for x in c)+(a,)
M={}
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True);M.clear()
def mat(name,col,rough=.6,metal=0,**k):
    """k: noise=(scale,strength,col2) bump=(scale,strength) trans, ior, alpha, coat, emit, stretch=(x,y,z), brick=(...)"""
    if name in M: return M[name]
    m=bpy.data.materials.new(name);m.use_nodes=True;nt=m.node_tree;n=nt.nodes;b=n['Principled BSDF'];L=nt.links.new
    b.inputs['Base Color'].default_value=hexc(col);b.inputs['Roughness'].default_value=rough;b.inputs['Metallic'].default_value=metal
    tc=n.new('ShaderNodeTexCoord');mp=n.new('ShaderNodeMapping');L(tc.outputs['Object'],mp.inputs[0]);mp.inputs['Scale'].default_value=k.get('stretch',(1,1,1))
    if 'rot' in k: mp.inputs['Rotation'].default_value=k['rot']
    if 'noise' in k:
        s,st,c2=k['noise'];t=n.new('ShaderNodeTexNoise');t.inputs['Scale'].default_value=s;t.inputs['Detail'].default_value=8;L(mp.outputs[0],t.inputs['Vector'])
        r=n.new('ShaderNodeValToRGB');r.color_ramp.elements[0].position=.5-st;r.color_ramp.elements[1].position=.5+st;r.color_ramp.elements[0].color=hexc(col);r.color_ramp.elements[1].color=hexc(c2);L(t.outputs[0],r.inputs[0]);L(r.outputs[0],b.inputs['Base Color'])
    if 'brick' in k:
        c2,mo,bw,rh,ms=k['brick'];t=n.new('ShaderNodeTexBrick');cb=n.new('ShaderNodeCombineXYZ');sp=n.new('ShaderNodeSeparateXYZ');L(mp.outputs[0],sp.inputs[0])
        ad=n.new('ShaderNodeMath');ad.operation='ADD';L(sp.outputs[0],ad.inputs[0]);L(sp.outputs[1],ad.inputs[1]);L(ad.outputs[0],cb.inputs[0]);L(sp.outputs[2] if not k.get('flat') else sp.outputs[1],cb.inputs[1])
        if k.get('flat'): L(sp.outputs[0],cb.inputs[0])
        L(cb.outputs[0],t.inputs['Vector']);t.inputs['Scale'].default_value=1;t.inputs['Color1'].default_value=hexc(col);t.inputs['Color2'].default_value=hexc(c2);t.inputs['Mortar'].default_value=hexc(mo);t.inputs['Brick Width'].default_value=bw;t.inputs['Row Height'].default_value=rh;t.inputs['Mortar Size'].default_value=ms
        if k.get('stack'): t.offset=0
        L(t.outputs[0],b.inputs['Base Color']);bp=n.new('ShaderNodeBump');bp.inputs['Strength'].default_value=.5;bp.inputs['Distance'].default_value=.02;bp.invert=True;L(t.outputs['Fac'] if 'Fac' in t.outputs else t.outputs[1],bp.inputs['Height']);L(bp.outputs[0],b.inputs['Normal'])
    if 'bump' in k:
        s,st=k['bump'];t=n.new('ShaderNodeTexNoise');t.inputs['Scale'].default_value=s;t.inputs['Detail'].default_value=6;L(mp.outputs[0],t.inputs['Vector']);bp=n.new('ShaderNodeBump');bp.inputs['Strength'].default_value=st;bp.inputs['Distance'].default_value=k.get('bdist',.05);L(t.outputs[0],bp.inputs['Height']);L(bp.outputs[0],b.inputs['Normal'])
    if 'trans' in k: b.inputs['Transmission Weight'].default_value=k['trans'];b.inputs['IOR'].default_value=k.get('ior',1.33)
    if 'alpha' in k: b.inputs['Alpha'].default_value=k['alpha']
    if 'coat' in k: b.inputs['Coat Weight'].default_value=k['coat'];b.inputs['Coat Roughness'].default_value=.08
    if 'sss' in k: b.inputs['Subsurface Weight'].default_value=k['sss'];b.inputs['Subsurface Radius'].default_value=(.1,.1,.12)
    if 'emit' in k: b.inputs['Emission Color'].default_value=hexc(col);b.inputs['Emission Strength'].default_value=k['emit']
    M[name]=m;return m
def tex(name,asset,size,flat=None,val=1,sat=1,bright=0,bump=.35,rot=(0,0,0),rough=None,coat=0,sss=0,metal=0,hue=.5):
    """Photo-scanned Poly Haven or ambientCG material, projected from all sides. size = how many meters one tile covers.
    flat = use this color and keep only the surface detail (painted walls, siding)."""
    if name in M: return M[name]
    m=bpy.data.materials.new(name);m.use_nodes=True;nt=m.node_tree;n=nt.nodes;b=n['Principled BSDF'];L=nt.links.new
    tc=n.new('ShaderNodeTexCoord');mp=n.new('ShaderNodeMapping');L(tc.outputs['Object'],mp.inputs[0]);mp.inputs['Scale'].default_value=(1/size,)*3;mp.inputs['Rotation'].default_value=rot
    def im(kind,color):
        p=assets.texture(asset,kind)
        if not p: return None
        t=n.new('ShaderNodeTexImage');t.image=bpy.data.images.load(p,check_existing=True);t.projection='BOX';t.projection_blend=.25
        if not color: t.image.colorspace_settings.name='Non-Color'
        L(mp.outputs[0],t.inputs['Vector']);return t
    if flat: b.inputs['Base Color'].default_value=hexc(flat)
    else:
        h=n.new('ShaderNodeHueSaturation');h.inputs['Hue'].default_value=hue;h.inputs['Value'].default_value=val;h.inputs['Saturation'].default_value=sat;L(im('Diffuse',True).outputs[0],h.inputs['Color'])
        g=n.new('ShaderNodeBrightContrast');g.inputs[1].default_value=bright;L(h.outputs[0],g.inputs[0]);L(g.outputs[0],b.inputs['Base Color'])
    if rough is None:
        t=im('Rough',False)
        if t: L(t.outputs[0],b.inputs['Roughness'])
    else: b.inputs['Roughness'].default_value=rough
    t=im('Displacement',False)
    if t: q=n.new('ShaderNodeBump');q.inputs['Strength'].default_value=bump;q.inputs['Distance'].default_value=.03*size;L(t.outputs[0],q.inputs['Height']);L(q.outputs[0],b.inputs['Normal'])
    b.inputs['Coat Weight'].default_value=coat;b.inputs['Coat Roughness'].default_value=.1;b.inputs['Metallic'].default_value=metal
    if sss: b.inputs['Subsurface Weight'].default_value=sss;b.inputs['Subsurface Radius'].default_value=(.1,.1,.12)
    M[name]=m;return m
def outdoors():
    """Window glass with a real garden behind it."""
    if 'pane' in M: return M['pane']
    m=bpy.data.materials.new('pane');m.use_nodes=True;nt=m.node_tree;n=nt.nodes;b=n['Principled BSDF'];L=nt.links.new
    tc=n.new('ShaderNodeTexCoord');sp=n.new('ShaderNodeSeparateXYZ');c=n.new('ShaderNodeCombineXYZ');c.inputs[1].default_value=1.1;e=n.new('ShaderNodeTexEnvironment');e.image=bpy.data.images.load(assets.hdri('suburban_garden','2k'))
    g=n.new('ShaderNodeBrightContrast');g.inputs[1].default_value=.08;L(tc.outputs['Object'],sp.inputs[0]);L(sp.outputs[0],c.inputs[0]);L(sp.outputs[2],c.inputs[2]);L(c.outputs[0],e.inputs[0]);L(e.outputs[0],g.inputs[0]);L(g.outputs[0],b.inputs['Base Color']);L(g.outputs[0],b.inputs['Emission Color'])
    b.inputs['Emission Strength'].default_value=.55;b.inputs['Roughness'].default_value=.05;b.inputs['Coat Weight'].default_value=.6
    M['pane']=m;return m
R90=(0,math.pi/2,0)
P=dict(
 wood=lambda:tex('wood','oak_veneer_01',.9,val=1.75,sat=.95,bump=.2),
 woodx=lambda:tex('woodx','oak_veneer_01',.9,val=1.75,sat=.95,bump=.2,rot=R90),
 floorw=lambda:tex('floorw','laminate_floor_02',1.6,val=1.15,sat=1.15,bump=.2,coat=.15),
 ply=lambda:tex('ply','oriented_strand_board',.9,val=1.35),
 shingle=lambda:tex('shingle','tarred_gravel',.45,val=1.0,sat=.4,bump=.9,rough=.95),
 shingle2=lambda:tex('shingle2','tarred_gravel',.45,val=1.75,sat=.4,bump=.9,rough=.95),
 wall=lambda:tex('wall','painted_plaster_wall',1.5,flat='#efeae2',bump=.25,rough=.85),
 siding=lambda:tex('siding','oak_veneer_01',1.1,flat='#e3e8e8',bump=.12,rough=.6),
 drywall=lambda:tex('drywall','painted_plaster_wall',1.5,flat='#f1ede6',bump=.15,rough=.9),
 insul=lambda:tex('insul','curly_teddy_natural',.3,flat='#edd48c',bump=1,rough=1,sss=.1),
 insulw=lambda:tex('insulw','curly_teddy_natural',.3,flat='#a97f45',bump=1,rough=.55),
 concrete=lambda:tex('concrete','brushed_concrete',1.3,val=2.3,sat=.5,bump=.5),
 soil=lambda:tex('soil','brown_mud_02',1.3,val=1.7,sat=1.1,bump=1),
 grass=lambda:tex('grass','leafy_grass',.9,val=1.15,sat=1.25,bump=1,hue=.545),
 brick=lambda:tex('brick','red_brick',.95,val=1.25,bump=.8),
 metal=lambda:mat('metal','#b9bec3',.32,.9),
 chrome=lambda:mat('chrome','#e2e5e8',.12,1),
 brass=lambda:mat('brass','#c9a14a',.3,.9),
 copper=lambda:mat('copper','#c77b4e',.3,.9),
 red=lambda:mat('red','#c62f1d',.4,coat=.4),
 orange=lambda:mat('orange','#d9541e',.45,coat=.2),
 blue=lambda:mat('blue','#2f6fd0',.4,coat=.3),
 pvc=lambda:mat('pvc','#f4f3ef',.35,coat=.2),
 black=lambda:mat('black','#23211f',.5),
 rubber=lambda:mat('rubber','#2c2a29',.8),
 porcelain=lambda:mat('porcelain','#fbfaf7',.12,coat=.8),
 plastic=lambda:mat('plastic','#f3f1ec',.35,coat=.2),
 cream=lambda:tex('cream','oak_veneer_01',1.0,flat='#e6dfd2',bump=.08,rough=.45),
 water=lambda:mat('water','#3f8fe0',.06,trans=.55,ior=1.33,coat=.5),
 waterv=lambda:mat('waterv','#2f7fe0',.12,coat=.8),
 ice=lambda:mat('ice','#d4ecfb',.12,trans=.55,ior=1.31,noise=(5,.3,'#f4fbff'),bump=(7,.35),coat=.6),
 snow=lambda:tex('snow','Snow010A',1.5,flat='#dfe7ef',bump=1,rough=.75,sss=.12),
 glass=lambda:mat('glass','#dcebf2',.03,trans=.95,ior=1.1),
 stain=lambda:mat('stain','#a9793a',.9,noise=(4,.25,'#c9a064')),
 mold=lambda:mat('mold','#3f4a34',1,noise=(20,.3,'#5b6a44'),bump=(40,1)),
 fabric=lambda:tex('fabric','rough_linen',.5,val=1.1,bump=.5),
 linen=lambda:tex('linen','cotton_jersey',.4,flat='#f1ede5',bump=.5,rough=1),
 card=lambda:mat('card','#c9a06d',.9,noise=(12,.4,'#bb9160')),
 heat=lambda:mat('heat','#d8431a',.5,emit=.3),
 hot=lambda:mat('hot','#ff5410',.5,emit=1.1),
 airflow=lambda:mat('airflow','#1391ad',.5,emit=.7),
 pane=lambda:outdoors(),
 paint=lambda:tex('paint','painted_plaster_wall',1.6,flat='#cdd9d5',bump=.25,rough=.85),
 backw=lambda:tex('backw','painted_plaster_wall',1.6,flat='#ddd5c8',bump=.25,rough=.9),
 steel=lambda:mat('steel','#cfd3d6',.28,.85),
 dark=lambda:mat('dark','#4a4642',.6),
 green=lambda:mat('green','#4d7c0f',.5),
 amber=lambda:mat('amber','#c98312',.45),
 rust=lambda:tex('rust','rust_coarse_01',.7,val=1.2),
 soot=lambda:tex('soot','burned_ground_01',1.2,val=.75,sat=.35,bump=.7),
 paper=lambda:mat('paper','#fdfcfa',.8),
 leaf=lambda:mat('leaf','#5f8f2f',.6),
 flame=lambda:mat('flame','#f56a00',.6,emit=.55),
 flameb=lambda:mat('flameb','#2f6bff',.5,emit=1),
 screen=lambda:mat('screen','#20384f',.12,coat=.8),
 dew=lambda:mat('dew','#eef7fc',.05,coat=1),
 stone=lambda:tex('stone','marble_01',2.6,val=1.25,sat=.4,bump=.05,rough=.25,coat=.3),
 throw=lambda:tex('throw','terry_cloth',.4,bump=.6,rough=1),
 lintm=lambda:tex('lintm','polar_fleece',.3,val=1.0,sat=.3,bump=1),
 ftile=lambda:tex('ftile','Tiles141',1.5,val=1.0,bump=.4,coat=.2),
 tile=lambda:mat('tile','#e8f0f1',.12,coat=.8),
)
def m(x): return P[x]() if isinstance(x,str) else x
def fin(o,ma,bevel=0,smooth=False,seg=3):
    o.data.materials.append(m(ma))
    if bevel:
        q=o.modifiers.new('b','BEVEL');q.width=bevel;q.segments=seg;q.limit_method='ANGLE'
    if smooth or bevel:
        for p in o.data.polygons:p.use_smooth=True
        if not smooth or bevel:
            w=o.modifiers.new('w','WEIGHTED_NORMAL')
    return o
_n=[0]
def eps(): _n[0]=(_n[0]+7)%41;return _n[0]*.00012+.0002
def box(x0,x1,y0,y1,z0,z1,ma,bevel=.006,rot=None):
    e=eps();x0-=e;x1+=e;y0-=e;y1+=e;z0-=e;z1+=e
    bpy.ops.mesh.primitive_cube_add(size=1,location=((x0+x1)/2,(y0+y1)/2,(z0+z1)/2));o=bpy.context.object;o.scale=(abs(x1-x0),abs(y1-y0),abs(z1-z0));bpy.ops.object.transform_apply(location=False,scale=True)
    if rot: o.rotation_euler=rot
    return fin(o,ma,bevel)
def prism(pts,y0,y1,ma,bevel=.004):
    """2D outline [(x,z)] pushed from y0 to y1."""
    e=eps();y0-=e;y1+=e;n=len(pts);v=[(x,y0,z) for x,z in pts]+[(x,y1,z) for x,z in pts];a=sum(pts[i][0]*pts[(i+1)%n][1]-pts[(i+1)%n][0]*pts[i][1] for i in range(n))
    f=[tuple(range(n)),tuple(range(2*n-1,n-1,-1))]+[(i,i+n,(i+1)%n+n,(i+1)%n) for i in range(n)]
    if a<0: f=[t[::-1] for t in f]
    me=bpy.data.meshes.new('p');me.from_pydata(v,[],f);me.update();o=bpy.data.objects.new('p',me);bpy.context.collection.objects.link(o)
    bpy.context.view_layer.objects.active=o;bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.mesh.normals_make_consistent(inside=False);bpy.ops.object.mode_set(mode='OBJECT')
    return fin(o,ma,bevel)
def tube(pts,r,ma,round_=.0,cyclic=False):
    """Pipe through 3D points; round_ = elbow radius."""
    c=bpy.data.curves.new('t','CURVE');c.dimensions='3D';c.bevel_depth=r;c.bevel_resolution=6;c.use_fill_caps=True
    P_=[Vector(p) for p in pts];out=[]
    for i,p in enumerate(P_):
        if round_ and 0<i<len(P_)-1:
            a=(P_[i-1]-p);b=(P_[i+1]-p);d=min(round_,a.length/2,b.length/2);A=p+a.normalized()*d;B=p+b.normalized()*d
            for k in range(9): t=k/8;out.append(A*(1-t)**2+p*2*t*(1-t)+B*t*t)
        else: out.append(p)
    s=c.splines.new('POLY');s.points.add(len(out)-1)
    for q,p in zip(s.points,out): q.co=(*p,1)
    s.use_cyclic_u=cyclic
    o=bpy.data.objects.new('t',c);bpy.context.collection.objects.link(o);c.materials.append(m(ma))
    for s in c.splines: s.use_smooth=True
    return o
def cyl(p,q,r,ma,bevel=.004,r2=None,v=48):
    p,q=Vector(p),Vector(q);d=q-p
    if r2 is None: bpy.ops.mesh.primitive_cylinder_add(radius=r,depth=d.length,vertices=v,location=(p+q)/2)
    else: bpy.ops.mesh.primitive_cone_add(radius1=r,radius2=r2,depth=d.length,vertices=v,location=(p+q)/2)
    o=bpy.context.object;o.rotation_euler=d.to_track_quat('Z','Y').to_euler();return fin(o,ma,bevel)
def stainm(ax):
    """Dried water stain: see-through, with a darker uneven edge. ax = the flat axis of the disk."""
    if f'stain{ax}' in M: return M[f'stain{ax}']
    m=bpy.data.materials.new('stain');m.use_nodes=True;nt=m.node_tree;n=nt.nodes;b=n['Principled BSDF'];L=nt.links.new;b.inputs['Roughness'].default_value=.9
    tc=n.new('ShaderNodeTexCoord');sp=n.new('ShaderNodeSeparateXYZ');ab=n.new('ShaderNodeMath');ab.operation='ABSOLUTE';t=n.new('ShaderNodeTexNoise');t.inputs['Scale'].default_value=2.6;t.inputs['Detail'].default_value=7
    q=n.new('ShaderNodeMath');q.operation='MULTIPLY_ADD';q.inputs[1].default_value=1.1;ad=n.new('ShaderNodeMath');ad.operation='ADD';ad.inputs[1].default_value=-.55
    L(tc.outputs['Object'],sp.inputs[0]);L(tc.outputs['Object'],t.inputs['Vector']);L(sp.outputs[ax],ab.inputs[0]);L(t.outputs[0],q.inputs[0]);L(ab.outputs[0],q.inputs[2]);L(q.outputs[0],ad.inputs[0])
    def ramp(st):
        r=n.new('ShaderNodeValToRGB');e=r.color_ramp.elements
        while len(e)<len(st): e.new(.5)
        for i,(p,c) in enumerate(st): e[i].position=p;e[i].color=c
        L(ad.outputs[0],r.inputs[0]);return r
    g=lambda v:(v,v,v,1)
    L(ramp([(.30,g(0)),(.36,g(.85)),(.46,g(.42)),(.62,g(.6)),(.7,g(.38)),(1,g(.55))]).outputs[0],b.inputs['Alpha']);L(ramp([(.3,hexc('#6e4516')),(.42,hexc('#9a6a2c')),(1,hexc('#a87a3c'))]).outputs[0],b.inputs['Base Color'])
    M[f'stain{ax}']=m;return m
def moldm(ax):
    """Speckled mold on a flat disk: dense in the middle, loose spots at the edge."""
    if f'moldp{ax}' in M: return M[f'moldp{ax}']
    m=bpy.data.materials.new('moldp');m.use_nodes=True;nt=m.node_tree;n=nt.nodes;b=n['Principled BSDF'];L=nt.links.new;b.inputs['Roughness'].default_value=1
    tc=n.new('ShaderNodeTexCoord');sp=n.new('ShaderNodeSeparateXYZ');ab=n.new('ShaderNodeMath');ab.operation='ABSOLUTE';L(tc.outputs['Object'],sp.inputs[0]);L(sp.outputs[ax],ab.inputs[0]);mp=n.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=[1e-6 if i==ax else 1 for i in range(3)];L(tc.outputs['Object'],mp.inputs[0])
    def no(sc,d): t=n.new('ShaderNodeTexNoise');t.inputs['Scale'].default_value=sc;t.inputs['Detail'].default_value=d;L(mp.outputs[0],t.inputs['Vector']);return t.outputs[0]
    def mth(op,x,y):
        q=n.new('ShaderNodeMath');q.operation=op
        for i,v in enumerate((x,y)):
            if isinstance(v,(int,float)): q.inputs[i].default_value=v
            else: L(v,q.inputs[i])
        return q.outputs[0]
    v=mth('ADD',mth('ADD',mth('MULTIPLY',no(24,5),1.5),mth('MULTIPLY',no(3,3),1.6)),mth('MULTIPLY',ab.outputs[0],.62));r=n.new('ShaderNodeValToRGB');r.color_ramp.elements[0].position=.46;r.color_ramp.elements[1].position=.66;L(mth('SUBTRACT',v,1.36),r.inputs[0]);L(mth('MULTIPLY',r.outputs[0],mth('GREATER_THAN',ab.outputs[0],.12)),b.inputs['Alpha'])
    c=n.new('ShaderNodeValToRGB');c.color_ramp.elements[0].position=.35;c.color_ramp.elements[1].position=.65;c.color_ramp.elements[0].color=hexc('#1d201c');c.color_ramp.elements[1].color=hexc('#525a49');L(no(22,5),c.inputs[0]);L(c.outputs[0],b.inputs['Base Color'])
    M[f'moldp{ax}']=m;return m
def ball(c,r,ma,s=(1,1,1),rot=None):
    if ma=='moldp': ma=moldm(min(range(3),key=lambda i:s[i]))
    if ma=='stain': ma=stainm(min(range(3),key=lambda i:s[i]))
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r,location=c,segments=40,ring_count=20);o=bpy.context.object;o.scale=s
    if rot:o.rotation_euler=rot
    return fin(o,ma,0,True)
def lathe(prof,c,ma,sx=1,sy=1,n=64):
    """prof [(radius,z)] spun round Z at c."""
    v=[];f=[];k=len(prof)
    for i in range(n):
        a=2*math.pi*i/n
        for r,z in prof: v.append((r*math.cos(a)*sx,r*math.sin(a)*sy,z))
    for i in range(n):
        j=(i+1)%n
        for t in range(k-1): f.append((i*k+t,j*k+t,j*k+t+1,i*k+t+1))
    me=bpy.data.meshes.new('l');me.from_pydata(v,[],f);me.update();o=bpy.data.objects.new('l',me);o.location=c;bpy.context.collection.objects.link(o);me.materials.append(m(ma))
    for p in me.polygons:p.use_smooth=True
    return o
def drop(c,r=.03,ma='waterv'):
    pr=[(0,r*2.6)]+[(r*.16*k**1.15,r*(2.6-.42*k)) for k in range(1,5)]+[(r*math.cos(a),r*math.sin(a)) for a in [.35-.25*i for i in range(0,8)]]+[(0,-r)]
    return lathe(pr,c,ma,n=32)
def arrow(p,q,ma='heat',r=.018):
    p,q=Vector(p),Vector(q);d=(q-p).normalized();h=q-d*r*6;cyl(p,h,r,ma,0);cyl(h,q,r*2.8,ma,0,r2=0.0005)
def blob(pts_fn,n,ma): 
    for i in range(n): c,r,s=pts_fn(i);ball(c,r,ma,s)
LAB=[]
def label(p,xy,txt,an='start',bold=False,sub=None,line=True): LAB.append(dict(p=p,xy=xy,t=txt,an=an,b=bold,s=sub,line=line))
def num(p,n): LAB.append(dict(p=p,n=n))
def note(xy,txt,an='start',bold=False,sub=None): LAB.append(dict(xy=xy,t=txt,an=an,b=bold,s=sub))
def view(center,width,az=-18,el=14,dist=30,lens=None):
    """Long-lens camera. az<0 = seen from the left."""
    cam=bpy.data.cameras.new('c');o=bpy.data.objects.new('c',cam);bpy.context.collection.objects.link(o);c=Vector(center)
    a,e=math.radians(az),math.radians(el);d=Vector((math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e)));o.location=c+d*dist;o.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler();cam.lens=36*dist/width;cam.clip_end=200;bpy.context.scene.camera=o
def render(name,out,samples=48,scale=1,light=1,shadow=None,h=None):
    s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.samples=samples;s.cycles.use_denoising=True;s.cycles.denoiser='OPENIMAGEDENOISE';s.cycles.max_bounces=8;s.render.film_transparent=True
    s.render.resolution_x=int(W*scale);s.render.resolution_y=int((h or H)*scale);s.view_settings.view_transform='Khronos PBR Neutral';s.view_settings.exposure=-.12
    w=bpy.data.worlds.new('w');s.world=w;w.use_nodes=True;nt=w.node_tree;bg=nt.nodes['Background'];e=nt.nodes.new('ShaderNodeTexEnvironment');e.image=bpy.data.images.load(assets.hdri('studio_small_09'));mp=nt.nodes.new('ShaderNodeMapping');tc=nt.nodes.new('ShaderNodeTexCoord');mp.inputs['Rotation'].default_value=(0,0,math.radians(200));nt.links.new(tc.outputs['Generated'],mp.inputs[0]);nt.links.new(mp.outputs[0],e.inputs[0]);nt.links.new(e.outputs[0],bg.inputs[0]);bg.inputs[1].default_value=.75*light
    def sun(rot,e,ang,col):
        l=bpy.data.lights.new('s','SUN');l.energy=e*light;l.angle=ang;l.color=col;o=bpy.data.objects.new('s',l);o.rotation_euler=rot;bpy.context.collection.objects.link(o)
    sun((math.radians(48),math.radians(8),math.radians(-38)),3.2,.12,(1,.95,.87));sun((math.radians(65),0,math.radians(50)),.7,.6,(.85,.92,1))
    if shadow is not None:
        bpy.ops.mesh.primitive_plane_add(size=60,location=(0,0,shadow));bpy.context.object.is_shadow_catcher=True
    s.render.filepath=f'{out}/{name}.png';s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGBA'
    bpy.context.view_layer.update();cam=s.camera;L=[]
    for l in LAB:
        l=dict(l)
        if l.get('p'): q=world_to_camera_view(s,cam,Vector(l['p']));l['px']=[q.x*W,(1-q.y)*(h or H)]
        L.append(l)
    json.dump(dict(w=W,h=h or H,labels=L),open(f'{out}/{name}.json','w'));LAB.clear()
    bpy.ops.render.render(write_still=True)
