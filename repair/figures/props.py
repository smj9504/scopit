from kit import *
def slope(x0,z0,x1,z1,y0,y1,raf=True,sh=True,t=.05,skip=()):
    d=math.hypot(x1-x0,z1-z0);ux,uz=(x1-x0)/d,(z1-z0)/d;nx,nz=(-uz,ux) if ux>0 else (uz,-ux)
    a=math.atan2(uz,ux) if ux>0 else math.atan2(-uz,-ux);raft=tex(f'raft{round(a*50)}','oak_veneer_01',.9,val=1.75,sat=.95,bump=.2,rot=(0,math.pi/2+a,0))
    p=lambda s,h:(x0+ux*s+nx*h,z0+uz*s+nz*h)
    prism([p(0,-t),p(d,-t),p(d,0),p(0,0)],y0,y1,'ply')
    if raf:
        y=y0
        while y<y1-.05: prism([p(0,-t-.17),p(d,-t-.17),p(d,-t),p(0,-t)],y,y+.07,raft);y+=(y1-y0-.07)/max(1,round((y1-y0)/.6))-1e-6
    if sh:
        n=max(4,int(d/.2));L=d/n
        for i in range(n):
            y=y0-.02-(.17 if i%2 else 0);j=0
            while y<y1:
                a,b=max(y0-.02,y),min(y1+.02,y+.35)
                if b>a+.02 and (i,j) not in skip: prism([p(i*L-.03,.02),p((i+1)*L+.03,.004),p((i+1)*L+.03,.014),p(i*L-.03,.042)],a,b,'shingle' if (i*7+j*3)%3 else 'shingle2',.003)
                y+=.36;j+=1
    return p,d
def win(x0,x1,z0,z1,y,mull=True,dpt=.08,f='plastic'):
    t=min(.05,(x1-x0)*.09);box(x0,x1,y,y+dpt,z0,z0+t,f);box(x0,x1,y,y+dpt,z1-t,z1,f);box(x0,x0+t,y,y+dpt,z0,z1,f);box(x1-t,x1,y,y+dpt,z0,z1,f);box(x0+t,x1-t,y+dpt*.55,y+dpt*.6,z0+t,z1-t,'pane',0)
    if mull: box((x0+x1)/2-.02,(x0+x1)/2+.02,y+.01,y+dpt-.01,z0,z1,f)
def door(x0,x1,z0,z1,y,ma='cream',knob=1):
    box(x0,x1,y,y+.05,z0,z1,ma,.008);w=x1-x0;h=z1-z0
    for a,b in((.08,.46),(.54,.94)): box(x0+w*.16,x1-w*.16,y-.012,y+.01,z0+h*a,z0+h*b,ma,.01)
    if knob: ball((x1-.09*w-.01,y-.045,z0+h*.5),.035,'brass')
def valve(c,r=.05,axis='x',ma='brass',h='red',wheel=False,closed=False,k=1,face=-1):
    x,y,z=c;v=dict(x=(1,0,0),z=(0,0,1))[axis];p=lambda a:(x+v[0]*a,y,z+v[2]*a)
    cyl(p(-.11*k),p(.11*k),r*1.25,ma);cyl(p(-.13*k),p(-.08*k),r*1.55,ma,.01,v=6);cyl(p(.08*k),p(.13*k),r*1.55,ma,.01,v=6);ball(c,r*1.5,ma)
    if axis=='x':
        cyl((x,y,z),(x,y,z+.17*k),r*.4,ma)
        if wheel:
            tube([(x+.17*k*math.cos(a),y+.17*k*math.sin(a),z+.18*k) for a in [i*math.pi/20 for i in range(40)]],.02*k,h,cyclic=True)
            for a in range(5): q=a*2*math.pi/5;cyl((x,y,z+.18*k),(x+.17*k*math.cos(q),y+.17*k*math.sin(q),z+.18*k),.012*k,h,0)
            ball((x,y,z+.18*k),.03*k,ma)
        elif closed: box(x-.035*k,x+.035*k,y-.42*k,y+.05*k,z+.15*k,z+.175*k,h,.01*k)
        else: box(x-.05*k,x+.42*k,y-.035*k,y+.035*k,z+.15*k,z+.175*k,h,.01*k)
    else:
        cyl((x,y,z),(x,y-.12*k,z),r*.4,ma);ball((x,y-.13*k,z),.055*k,h,(1.5,.4,.8))
def house(hw=2.4,D=2.2,lv=(0,2.1),roof=1.5,base=None,back='backw',over=.35,sh=True):
    """Cutaway house: front open at y=0. lv = floor heights, last = ceiling."""
    z0,zt=lv[0],lv[-1]
    box(-hw,hw,D,D+.12,z0,zt,back,0)
    for s in(-1,1): box(min(s*hw,s*(hw-.05)),max(s*hw,s*(hw-.05)),0,D,z0,zt,'siding');box(min(s*(hw-.05),s*(hw-.15)),max(s*(hw-.05),s*(hw-.15)),0,D,z0,zt,'wood',.003)
    for i,z in enumerate(lv): box(-hw,hw,0,D,z-.1,z,'woodx' if i<len(lv)-1 else 'drywall')
    for s in(-1,1): slope(s*(hw+over),zt-over*roof/hw+.04,0,zt+roof+.04,0,D+.1,sh=sh)
    prism([(-hw,zt),(hw,zt),(0,zt+roof-.02)],D,D+.08,'siding',0)
    if base: box(-hw,-hw+.18,0,D,z0-base,z0-.1,'concrete');box(hw-.18,hw,0,D,z0-base,z0-.1,'concrete');box(-hw,hw,0,D,z0-base-.1,z0-base,'concrete');box(-hw,hw,D,D+.12,z0-base,z0-.1,'concrete')
def ground(xs,D,z,dep,y0=0,gr=170):
    for a,b in xs: box(a,b,y0,D,z-dep,z-.05,'soil',.01);box(a,b,y0,D,z-.05,z,'grass',.01);lawn(a+.03,b-.03,y0+.03,D-.03,z,int((b-a)*(D-y0)*gr))
def tub(x,y,z,L=1.5,ma='porcelain'):
    box(x,x+L,y,y+.06,z,z+.52,ma,.03);box(x,x+L,y+.64,y+.7,z,z+.52,ma,.03);box(x,x+.07,y,y+.7,z,z+.52,ma,.03);box(x+L-.07,x+L,y,y+.7,z,z+.52,ma,.03);box(x,x+L,y,y+.7,z,z+.1,ma,.03);box(x-.03,x+L+.03,y-.03,y+.06,z+.5,z+.55,ma,.02);box(x-.03,x+L+.03,y+.64,y+.72,z+.5,z+.55,ma,.02);box(x-.03,x+.07,y,y+.7,z+.5,z+.55,ma,.02);box(x+L-.07,x+L+.03,y,y+.7,z+.5,z+.55,ma,.02)
def wc(x,y,z,k=1):
    pr=[(.0,.02),(.16,.0),(.165,.03),(.14,.12),(.125,.2),(.15,.29),(.215,.37),(.235,.42),(.235,.435),(.19,.435),(.17,.38),(.1,.28),(0,.24)]
    lathe([(a*k,b*k) for a,b in pr],(x,y,z),'porcelain',1,1.3);lathe([(a*k,b*k) for a,b in[(.0,.45),(.24,.45),(.245,.465),(.23,.48),(0,.485)]],(x,y,z),'plastic',1,1.3)
    box(x-.13*k,x+.13*k,y+.18*k,y+.44*k,z,z+.38*k,'porcelain',.04);box(x-.26*k,x+.26*k,y+.28*k,y+.5*k,z+.4*k,z+.86*k,'porcelain',.03);box(x-.28*k,x+.28*k,y+.26*k,y+.51*k,z+.86*k,z+.91*k,'porcelain',.012)
def stain(x0,x1,y0,y1,z): 
    ball(((x0+x1)/2,(y0+y1)/2,z),1,'stain',((x1-x0)/2,(y1-y0)/2,.004))
def molds(n,fx,ma='mold',seed=1):
    random.seed(seed)
    for i in range(n): c,r,s=fx(random.random,i);ball(c,r,ma,s)
def lawn(x0,x1,y0,y1,z,n=260,size=.05):
    """Real grass blades on top of a ground() block."""
    tint(scatter('grass_medium_01',x0,x1,y0,y1,z,n,size,pick=[0,3,4,5,6,8,9,10,11]),2.6,1.1,.52)
def rough(o,st=.03,size=.25,voxel=.035):
    """Makes a block soft and uneven: snow, insulation, bedding, clothes, dirt."""
    r=o.modifiers.new('r','REMESH');r.mode='VOXEL';r.voxel_size=voxel;r.use_smooth_shade=True
    t=bpy.data.textures.get(f'cl{size}') or bpy.data.textures.new(f'cl{size}','CLOUDS');t.noise_scale=size;t.noise_depth=3
    d=o.modifiers.new('d','DISPLACE');d.texture=t;d.texture_coords='GLOBAL';d.strength=st*2;d.mid_level=.5
    s=o.modifiers.new('s','SMOOTH');s.factor=.5;s.iterations=3
    return o
def batt(x0,x1,y0,y1,z0,z1,ma='insul'):
    """Fiberglass insulation."""
    return rough(box(x0,x1,y0,y1,z0,z1,ma,.04),.035,.12,.03)
def bed(x,y,z,w=1.0,d=1.5,ma='throw',k=1):
    """Bed with its head toward the back wall. (x, y) = middle of the foot end."""
    box(x-w/2,x+w/2,y,y+d,z+.08*k,z+.26*k,'wood',.02)
    for sx in(-1,1):
        for yy in(y+.06,y+d-.06): box(x+sx*(w/2-.05)-.03,x+sx*(w/2-.05)+.03,yy-.03,yy+.03,z,z+.1*k,'wood')
    box(x-w/2-.02,x+w/2+.02,y+d,y+d+.06,z,z+.85*k,'wood',.02);box(x-w/2+.02,x+w/2-.02,y+.02,y+d,z+.26*k,z+.46*k,'linen',.06)
    rough(box(x-w/2-.03,x+w/2+.03,y-.03,y+d*.66,z+.2*k,z+.53*k,ma,.05),.03,.3,.03);rough(box(x-w/2-.032,x+w/2+.032,y+d*.58,y+d*.7,z+.3*k,z+.56*k,'linen',.05),.02,.3,.03)
    for s in((-.24,.24) if w>.8 else (0,)): ball((x+s*w,y+d*.86,z+.53*k),.22*w,'linen',(1.0,.72,.42))
def clothes(x,y,z,h,ma,w=.42):
    """One hanging garment, seen edge-on."""
    rough(box(x-.055,x+.055,y-w/2,y+w/2,z-h,z-.05,ma,.03),.02,.14,.02);tube([(x,y-w/2+.03,z-.07),(x,y,z-.0),(x,y+w/2-.03,z-.07)],.008,'wood');tube([(x,y,z),(x,y,z+.05)],.006,'steel')
def picture(x,y,z,w=.6): prop('hanging_picture_frame_02',x,y,z,w=w,drop_mat='glass')
