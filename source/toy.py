import bpy,sys,math,random
from mathutils import Vector
from math import pi,sin,cos,radians as R
name,W,H,SPP,frames,out=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),sys.argv[5],sys.argv[6]
N=24
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene; C=S.collection
def lin(h):
    f=lambda c:c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4
    return [f(int(h[i:i+2],16)/255) for i in(1,3,5)]+[1]
def mat(n,h,rough=.32,metal=0,coat=.6,emit=0):
    m=bpy.data.materials.new(n); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=lin(h); b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal
    b.inputs['Coat Weight'].default_value=coat; b.inputs['Coat Roughness'].default_value=.12
    if emit: b.inputs['Emission Color'].default_value=lin(h); b.inputs['Emission Strength'].default_value=emit
    return m
IV=mat('iv','#fff3e0'); RD=mat('rd','#f4431f'); YE=mat('ye','#ffbe1a'); BL=mat('bl','#2145d6'); INK=mat('ink','#1b1714',.45)
BR=mat('br','#e9a93a',.2,1,.3); ST=mat('st','#c9ced6',.25,1,.2); PAP=mat('pap','#fffaf0',.7,0,0); KR=mat('kr','#d99a5b',.65,0,0); GL=mat('gl','#8fd3ff',.08,0,1); PK=mat('pk','#ffa9b8'); DB=mat('db','#142a8c')
def add(o,m,p=None):
    C.objects.link(o) if o.name not in C.objects else None
    o.data.materials.append(m) if m else None
    if p:o.parent=p
    return o
def bev(o,b,s=4):
    if b: 
        k=o.modifiers.new('b','BEVEL');k.width=b;k.segments=s;k.limit_method='ANGLE';k.angle_limit=R(35)
    for f in o.data.polygons:f.use_smooth=True
    k=o.modifiers.new('n','WEIGHTED_NORMAL');k.keep_sharp=True
def mesh(v,f,m,b=0,p=None,loc=(0,0,0),rot=(0,0,0),s=4):
    me=bpy.data.meshes.new('m');me.from_pydata(v,[],f);me.update();o=bpy.data.objects.new('o',me);add(o,m,p);bev(o,b,s);o.location=loc;o.rotation_euler=rot;return o
def box(sz,loc,m,b=.08,p=None,rot=(0,0,0)):
    x,y,z=[a/2 for a in sz];v=[(i,j,k) for i in(-x,x) for j in(-y,y) for k in(-z,z)]
    return mesh(v,[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],m,b,p,loc,rot)
def poly(pts,d,m,b=.05,p=None,loc=(0,0,0),rot=(0,0,0)):
    "pts in XZ, extruded along Y; give them clockwise seen from -y or not, normals fixed"
    n=len(pts);v=[(x,-d/2,z) for x,z in pts]+[(x,d/2,z) for x,z in pts]
    area=sum(pts[i][0]*pts[(i+1)%n][1]-pts[(i+1)%n][0]*pts[i][1] for i in range(n))
    f=[tuple(range(n)),tuple(range(2*n-1,n-1,-1))]+[(i,i+n,(i+1)%n+n,(i+1)%n) for i in range(n)]
    if area<0:f=[t[::-1] for t in f]
    return mesh(v,f,m,b,p,loc,rot)
def cyl(r,h,loc,m,b=.04,p=None,rot=(0,0,0),n=64,r2=None):
    r2=r if r2 is None else r2
    v=[(r*cos(2*pi*i/n),r*sin(2*pi*i/n),-h/2) for i in range(n)]+[(r2*cos(2*pi*i/n),r2*sin(2*pi*i/n),h/2) for i in range(n)]
    f=[tuple(range(n-1,-1,-1)),tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
    return mesh(v,f,m,b,p,loc,rot)
def ball(r,loc,m,p=None,sc=(1,1,1)):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r,segments=48,ring_count=24,location=loc);o=bpy.context.object;o.scale=sc;o.data.materials.append(m)
    for f in o.data.polygons:f.use_smooth=True
    if p:o.parent=p
    return o
def tor(R1,r,loc,m,p=None,rot=(0,0,0)):
    bpy.ops.mesh.primitive_torus_add(major_radius=R1,minor_radius=r,major_segments=64,minor_segments=20,location=loc,rotation=rot);o=bpy.context.object;o.data.materials.append(m)
    for f in o.data.polygons:f.use_smooth=True
    if p:o.parent=p
    return o
def emp(loc=(0,0,0),rot=(0,0,0),p=None,sc=1):
    o=bpy.data.objects.new('e',None);C.objects.link(o);o.location=loc;o.rotation_euler=rot;o.scale=(sc,)*3
    if p:o.parent=p
    return o
def shape(loops,ext,b,m,p=None,loc=(0,0,0),rot=(0,0,0)):
    "2D curve in XY with holes, extruded along Z"
    c=bpy.data.curves.new('c','CURVE');c.dimensions='2D';c.fill_mode='BOTH';c.extrude=ext;c.bevel_depth=b;c.bevel_resolution=4;c.offset=-b
    for L in loops:
        s=c.splines.new('POLY');s.points.add(len(L)-1)
        for q,(x,y) in zip(s.points,L):q.co=(x,y,0,1)
        s.use_cyclic_u=True
    o=bpy.data.objects.new('c',c);add(o,m,p);o.location=loc;o.rotation_euler=rot;return o
circ=lambda r,x=0,y=0,n=48,sx=1:[(x+sx*r*cos(2*pi*i/n),y+r*sin(2*pi*i/n)) for i in range(n)]
def key(loc,rot,sc=1,p=None,m=BR):
    "shaft along local X, butterfly bow at far end; returns the spinning empty"
    h=emp(loc,rot,p,sc);k=emp(p=h)
    cyl(.16,1.0,(.5,0,0),m,.03,k,(0,R(90),0));cyl(.27,.16,(.12,0,0),m,.04,k,(0,R(90),0))
    pts=[]
    # peanut outline: two lobes along local Z joined by a waist
    for i in range(120):
        a=2*pi*i/120;r=.36+.72*abs(sin(a))**1.5
        pts.append((1.45+r*cos(a)*1.0,r*sin(a)*1.12))
    shape([pts,circ(.33,1.45,.66,40),circ(.33,1.45,-.66,40)],.05,.07,m,k,rot=(R(90),0,0))
    return k
def gear(r,t,loc,m,p=None,rot=(0,0,0),w=.12,hole=.3):
    L=[]
    for i in range(t):
        for u,q in((-.32,.86),(-.2,1.04),(.2,1.04),(.32,.86)):
            a=2*pi*(i+u)/t;L.append((r*q*cos(a),r*q*sin(a)))
    h=emp(loc,rot,p);g=emp(p=h)
    ls=[L]+([circ(r*.16,r*.5*cos(2*pi*i/5),r*.5*sin(2*pi*i/5),24) for i in range(5)] if hole else [])
    shape(ls,w/2,.025,m,g);cyl(r*.2,w*2.2,(0,0,0),BR,.03,g);return g
def wheel(loc,r,m,p=None):
    w=emp(loc,(R(90),0,0),p);cyl(r,.32,(0,0,0),INK,.08,w);cyl(r*.62,.36,(0,0,0),m,.05,w);cyl(r*.2,.44,(0,0,0),BR,.04,w)
    return w
def parcel(loc,s=.6,p=None,m=KR,tape=IV,rot=(0,0,0)):
    g=emp(loc,rot,p);box((s,s,s*.8),(0,0,s*.4),m,.03,g);box((s*.22,s*1.012,s*.812),(0,0,s*.4),tape,.012,g);return g
def awning(x0,x1,y,z,cols,p=None,d=.75,drop=.42):
    n=9;w=(x1-x0)/n
    for i in range(n):
        g=emp((x0+w*(i+.5),y,z),(math.atan2(drop,d),0,0),p);L=math.hypot(d,drop)
        box((w*.985,L,.09),(0,-L/2,0),cols[i%2],.02,g)
        cyl(w*.49,.09,(0,-L,0),cols[i%2],.02,g)
def belt(x0,x1,y,z,w,p,t,m=INK,pitch=1.5,mk=None,legs=True,rail=ST):
    L=x1-x0
    pts=[(x0+.0,z-.17),(x1,z-.17)]
    loop=[(x1+.17*cos(a),z-.17+.17*sin(a)) for a in[pi/2-pi*i/12 for i in range(13)]]+[(x0+.17*cos(a),z-.17+.17*sin(a)) for a in[-pi/2-pi*i/12 for i in range(13)]]
    poly(loop,w,m,.02,p,(0,y,0))
    for s in(-1,1):box((L+.2,.07,.2),((x0+x1)/2,y+s*(w/2+.05),z-.15),rail,.03,p)
    k=int(L/.45)
    for i in range(k):cyl(.06,.05,(x0+L*(i+.5)/k,y-w/2-.1,z-.15),BR,.01,p,(R(90),0,0),24)
    if legs:
        for x in(x0+.3,x1-.3):box((.12,w*.8,z-.3-legs),(x,y,(z-.3+legs)/2),rail,.03,p)
SPIN=[];MOVE=[]   # (obj, axis, total angle)  /  (obj, dx)
def window(x,y,z,w,h,p,fr=IV):
    box((w+.14,.08,h+.14),(x,y,z),fr,.03,p);box((w,.1,h),(x,y-.01,z),GL,.02,p);box((.05,.12,h),(x,y-.015,z),fr,.01,p)
def shop(p,x,body,cols,door):
    box((2.7,2.3,2.0),(x,.1,1.0),body,.12,p);box((2.9,2.5,.2),(x,.1,2.08),cols[0],.07,p)
    box((2.3,.14,.5),(x,-1.0,2.42),cols[0],.08,p)
    for i in range(4):ball(.075,(x-.75+i*.5,-1.1,2.42),IV,p)
    awning(x-1.38,x+1.38,-1.02,1.86,cols,p)
    box((.72,.1,1.3),(x+.72,-1.07,.68),door,.05,p);ball(.06,(x+.5,-1.15,.66),BR,p);window(x-.45,-1.06,.8,1.1,.75,p,cols[0])
def works(p,x,body,roof,win,ch):
    n=3;w=1.15
    box((w*n,2.4,1.7),(x,.1,.85),body,.1,p)
    for i in range(n):
        a=x-w*n/2+w*i
        poly([(a+.02,1.66),(a+w-.02,1.66),(a+w-.02,1.78),(a+.02,2.5)],2.4,roof,.05,p,(0,.1,0))
    for i in range(n):window(x-w+w*i,-1.12,1.05,.62,.5,p,win)
    cyl(.24,1.9,(x+w*n/2-.4,.75,2.55),ch,.05,p,r2=.19);cyl(.26,.2,(x+w*n/2-.4,.75,3.42),IV,.05,p)
G=emp(); T=[];cam=dict(az=24,el=22,dist=24,tgt=(0,0,1.4),span=9)
def upd(f):pass
def ent(t,n):return max(.001,min(1,t/.22,(n-t)/.22))
if name=='home':
    box((9.2,3.9,.62),(0,-.15,-.31),BL,.16,G);box((9.4,4.1,.16),(0,-.15,-.06),IV,.06,G)
    for x in(-3.3,-1.1,1.1,3.3):T.append(wheel((x,-2.0,-.78),.46,YE,G));T.append(wheel((x,1.7,-.78),.46,YE,G))
    shop(G,-2.75,IV,(YE,IV),BL);works(G,2.45,IV,YE,BL,BL)
    belt(-1.35,4.1,-1.72,.62,.62,G,0,legs=.02)
    P=[parcel((0,0,0),.46,G,[KR,YE,IV,KR][i],[IV,BL,YE,BL][i]) for i in range(4)]
    K=key((4.6,-.15,.9),(0,0,0),1.35,G)
    g1=gear(.62,12,(-.35,-.6,1.35),YE,G,(R(90),0,0));g2=gear(.42,8,(.05,-.6,2.24),RD if 0 else BL,G,(R(90),0,0))
    box((.5,1.2,2.0),(-.62,.3,1.0),IV,.06,G)
    def upd(u):
        K.rotation_euler.x=R(18)+pi*u
        g1.rotation_euler.z=-2*pi*u*2/12;g2.rotation_euler.z=R(8)+2*pi*u*2/8
        for i,q in enumerate(P):q.location=(-1.12+(i+u)*1.24,-1.72,.625);q.scale=(ent(i+u,4),)*3
    cam.update(tgt=(1.0,0,1.0),span=13.2,el=20,az=24)
if name=='small':
    # cash register that is wound up, with a phone, parcels
    box((3.9,3.0,.8),(0,0,.4),RD,.16,G);box((3.4,.12,.44),(0,-1.5,.42),IV,.06,G);cyl(.12,.12,(0,-1.6,.42),BR,.03,G,(R(90),0,0))
    poly([(-1.5,.8),(1.2,.8),(1.2,2.7),(.35,2.7),(-1.5,1.35)],3.4,IV,.14,G,rot=(0,0,R(90)))
    a=math.atan2(1.35,1.85)
    kb=emp((0,-1.5,1.35),(a,0,0),G)  # sloped face
    ks=[]
    for r in range(4):
        for c in range(4):
            m=[YE,YE,YE,BL][c] if r<3 else [RD,YE,YE,BL][c]
            ks.append(cyl(.2,.2,(-1.0+c*.56,.42+r*.5,.1),m,.06,kb))
    box((.5,.95,.24),(1.24,.68,.1),BL,.08,kb);box((.5,.95,.24),(1.24,1.72,.1),RD,.08,kb)
    box((2.5,.7,.95),(0,.72,3.1),RD,.14,G);box((2.1,.1,.6),(0,.36,3.12),INK,.05,G)
    chk=emp((0,.29,3.12),(0,0,0),G)
    bars=[box((.2,.05,.1),(-.75+i*.3,.29,3.0),YE,.01,G) for i in range(6)]
    # receipt
    rc=box((1.1,.03,1.5),(0,.9,4.1),PAP,.01,G,(R(-8),0,0))
    for i in range(4):box((.75-.15*(i%2),.03,.07),(-.05,.87-.0,3.85+i*.24),INK,.005,G,(R(-8),0,0))
    K=key((1.75,.45,1.75),(0,0,0),1.15,G)
    # phone with bubbles
    ph=emp((-3.1,-.6,0),(R(-14),0,R(18)),G);box((1.3,.2,2.5),(0,0,1.27),BL,.13,ph);box((1.12,.06,2.2),(0,-.09,1.27),IV,.08,ph)
    for i,(x,w,m) in enumerate([(-.1,.7,YE),(.12,.66,RD),(-.05,.8,YE)]):box((w,.09,.38),(x,-.14,2.0-i*.52),m,.1,ph)
    P=[parcel((-2.5,-2.1,0),.85,G,rot=(0,0,.3)),parcel((2.6,-1.5,0),.95,G,YE,IV,(0,0,-.25)),parcel((2.5,-1.45,.76),.6,G,KR,RD,(0,0,.15))]
    def upd(u):
        K.rotation_euler.x=R(18)+pi*u
        for i,k in enumerate(ks):
            k.location.z=.1-.09*max(0,cos(2*pi*(u-((i*7)%16)/16)))**6
        for i,b in enumerate(bars):
            h=.1+.32*(.5+.5*sin(2*pi*(u+i*.17)));b.scale.z=h/.1;b.location.z=2.92+h/2
    cam.update(tgt=(.15,0,2.0),span=9.0,el=20,az=22)
if name=='medium':
    box((10.4,4.6,.5),(0,-.3,-.25),IV,.14,G);box((10.6,4.8,.14),(0,-.3,-.03),YE,.05,G)
    works(G,-1.2,IV,RD,YE,RD);
    for i,m in enumerate((YE,IV)):
        x=2.0+i*1.35;cyl(.6,2.3,(x,.7,1.35),m,.06,G);cyl(.6,.45,(x,.7,2.72),ST,.03,G,r2=.1)
        for z in(.7,1.4,2.1):tor(.605,.035,(x,.7,z),ST,G)
    belt(-4.7,4.6,-1.75,.85,.8,G,0,legs=.02)
    P=[parcel((0,0,0),.62,G,[KR,RD,IV,YE][i%4],[IV,YE,RD,IV][i%4]) for i in range(8)]
    # portal scanner
    box((.9,1.5,.95),(-1.5,-1.75,1.72),RD,.14,G);box((.6,.06,.4),(-1.5,-2.51,1.8),INK,.04,G)
    for s in(-1,1):box((.9,.16,1.3),(-1.5,-1.75+s*.67,.65),RD,.05,G)
    sb=[box((.08,.04,.05),(-1.68+i*.12,-2.54,1.72),YE,.008,G) for i in range(4)]
    # arm
    cyl(.42,.35,(2.1,-.62,.17),INK,.06,G);A=emp((2.1,-.62,.35),(0,0,0),G);cyl(.3,.4,(0,0,.2),YE,.06,A)
    B=emp((0,0,.4),(0,0,0),A);box((.3,.3,1.5),(0,0,.7),YE,.1,B);cyl(.24,.42,(0,0,1.45),INK,.05,B,(R(90),0,0))
    D=emp((0,0,1.45),(0,0,0),B);box((.24,.24,1.2),(0,0,.55),YE,.08,D);cyl(.17,.3,(0,0,1.15),INK,.04,D);
    E=emp((0,0,1.25),(0,0,0),D)
    for s in(-1,1):box((.08,.2,.3),(s*.16,0,.12),ST,.02,E)
    g1=gear(.6,12,(-3.75,-.2,1.2),YE,G,(R(90),0,0));g2=gear(.42,8,(-3.55,-.2,2.16),RD,G,(R(90),0,0));box((1.3,.7,1.6),(-3.85,.4,.8),IV,.1,G);box((.5,.4,2.5),(-3.55,.35,1.25),IV,.1,G)
    K=key((5.2,-.3,.95),(0,0,0),1.4,G)
    def upd(u):
        K.rotation_euler.x=R(18)+pi*u
        g1.rotation_euler.z=-2*pi*u*2/12;g2.rotation_euler.z=R(8)+2*pi*u*2/8
        for i,q in enumerate(P):q.location=(-4.4+(i+u)*1.13,-1.75,.855);q.scale=(ent(i+u,8),)*3
        w=.5-.5*cos(2*pi*u)
        A.rotation_euler.z=R(-90+0);B.rotation_euler.y=R(8-10*w);D.rotation_euler.y=R(120-26*w)
        for i,b in enumerate(sb):b.scale.z=1.5+3*(.5+.5*sin(2*pi*(u+i*.25)))
    cam.update(tgt=(1.05,-.2,1.05),span=14.4,el=21,az=24)
if name=='order':
    # sheets fly from a heap into trays
    random.seed(4)
    box((6.2,3.2,.3),(0,0,-.15),BL,.12,G)
    items=[]
    for col in range(3):
        x=-2+col*2;m=[YE,RD,IV][col]
        box((1.75,2.2,.12),(x,0,.06),m,.04,G);box((1.75,.1,.62),(x,1.08,.3),m,.04,G)
        for s in(-1,1):box((.1,2.2,.62),(x+s*.83,0,.3),m,.04,G)
        for i in range(8):
            g=emp(p=G);kind=(col+i)%4
            box((1.35,1.8,.035),(0,0,0),PAP if kind!=1 else KR,.01,g)
            if kind==1:
                for s in(-1,1):box((1.0,.03,.012),(s*.0,.45,.022),INK,.003,g,(0,0,s*.35))
                cyl(.13,.03,(0,.28,.03),RD,.01,g)
            elif kind==3:
                for r in range(4):
                    for c in range(3):box((.32,.26,.01),(-.4+c*.4,-.5+r*.36,.02),[BL,YE,RD,PK][(r*3+c*5+i)%4] if (r+c+i)%2 else ST,.003,g)
            else:
                for r in range(5):box((.95-.25*(r%2),.07,.01),(-.05-.125*(r%2),.6-r*.27,.02),INK,.003,g)
                box((.3,.3,.012),(.4,-.6,.02),BL if kind else RD,.003,g)
            a=random.uniform(0,2*pi);r=random.uniform(.3,3.4)
            st=((r*cos(a)*1.1,r*sin(a)*.55-.3,random.uniform(.5,4.4)),(random.uniform(-1.1,1.1),random.uniform(-1.0,1.0),random.uniform(-3,3)))
            en=((x+random.uniform(-.04,.04),-.02+random.uniform(-.04,.04),.15+i*.045),(0,0,random.uniform(-.04,.04)))
            items.append((g,st,en,random.uniform(0,.35)+i*.03))
    def upd(u):
        t=u*N/(N-1)
        for g,s,e,d in items:
            k=max(0,min(1,(t-d)/(1-.58)));k=k*k*(3-2*k)
            g.location=[a+(b-a)*k for a,b in zip(s[0],e[0])];g.location.z+=sin(pi*k)*.9
            g.rotation_euler=[a+(b-a)*k for a,b in zip(s[1],e[1])]
    cam.update(tgt=(0,0,1.7),span=8.9,el=32,az=20)
if name=='bricks':
    def brick(x,z,w,m):
        box((w-.03,1.5,.86),(x,0,z+.43),m,.07,G)
        for i in range(int(w/.75)):
            for y in(-.36,.36):cyl(.23,.2,(x-w/2+.375+i*.75,y,z+.95),m,.04,G)
    brick(-1.5,0,3,BL);brick(1.5,0,3,YE);brick(-2.25,.88,1.5,IV);brick(2.25,.88,1.5,RD)
    brick(-1.5,1.76,3,YE);brick(1.87,1.76,2.25,BL)
    brick(0,1.9,2.94,BR) if 0 else None
    g=emp((0,0,.0),(0,R(0),0),G)
    G2=G;G=g;brick(0,.88,2.94,BR);G=G2
    key((0,-.72,1.35),(0,0,R(-90)),.62,g).rotation_euler.x=R(60)
    cam.update(tgt=(0,0,1.45),span=7.6,el=22,az=26)
if name=='audit':
    # magnifier over a gear train
    box((5.4,3.6,.3),(0,0,-.15),IV,.12,G)
    gear(1.15,18,(-1.3,.2,.2),YE,G,w=.26);gear(.78,12,(.72,.45,.2),BL,G,(0,0,R(6)),.26);gear(.55,8,(1.75,-.55,.2),RD,G,(0,0,R(12)),.26)
    h=emp((.75,-.15,1.45),(R(38),R(0),R(-32)),G)
    tor(1.05,.13,(0,0,0),BR,h);lens=cyl(1.0,.05,(0,0,0),None or GL,.02,h)
    gm=bpy.data.materials.new('lens');gm.use_nodes=True;b=gm.node_tree.nodes['Principled BSDF'];b.inputs['Transmission Weight'].default_value=1;b.inputs['Roughness'].default_value=.02;b.inputs['IOR'].default_value=1.12;b.inputs['Base Color'].default_value=lin('#dff2ff');lens.data.materials[0]=gm
    cyl(.1,.4,(0,-1.3,0),BR,.02,h,(R(90),0,0));cyl(.19,1.6,(0,-2.2,0),RD,.08,h,(R(90),0,0))
    cam.update(tgt=(.1,-.3,.8),span=7.2,el=34,az=16)
if name=='mark':
    g=parcel((0,0,0),2.6,G,KR,IV,(0,0,R(-8)))
    box((1.3,.03,1.3),(-.45,-1.33,1.0),PAP,.01,g)
    random.seed(7);n=12
    for i in range(n):
        for j in range(n):
            if i==0 or j==0 or (i==n-1 and j%2==0) or (j==n-1 and i%2==1) or (0<i<n-1 and 0<j<n-1 and random.random()<.5):
                box((.0925,.02,.0925),(-.45-.5+i*.0925,-1.352,.5+j*.0925),INK,0,g)
    h=emp((2.7,-1.9,1.35),(0,0,R(-50)),G)
    box((.7,1.3,.62),(0,0,.4),RD,.18,h);box((.56,.1,.42),(0,.65,.4),INK,.05,h);box((.42,.5,1.35),(0,-.3,-.45),BL,.14,h,(R(-16),0,0));box((.14,.16,.3),(0,.05,-.08),YE,.04,h)
    cam.update(tgt=(.65,-.4,1.1),span=6.6,el=18,az=10)
if name=='plan':
    box((5.6,.3,3.6),(0,0,1.95),IV,.14,G);box((5.6,.36,.62),(0,-.02,3.5),RD,.14,G)
    for x in(-1.7,1.7):tor(.2,.055,(x,-.05,3.86),ST,G,(0,R(90),0))
    for i in range(1,7):box((.03,.02,2.7),(-2.7+i*.77,-.16,1.75),ST,0,G)
    for r,(a,w,m) in enumerate([(0,2.2,BL),(1.5,1.6,YE),(.7,1.45,RD),(2.4,2.5,BL),(3.3,1.8,YE)]):box((w,.26,.36),(-2.5+a+w/2,-.24,2.85-r*.52),m,.09,G)
    box((5.0,1.8,.24),(0,.2,.0),BL,.1,G)
    parcel((2.2,-1.0,-.1),.7,G,KR,IV,(0,0,.3))
    key((2.8,0,1.9),(0,0,0),.75,G).rotation_euler.x=R(20)
    cam.update(tgt=(.9,0,1.85),span=8.6,el=14,az=24)
if name=='time':
    cyl(1.55,.6,(0,0,1.9),RD,.14,G,(R(90),0,0));cyl(1.28,.64,(0,0,1.9),IV,.05,G,(R(90),0,0))
    for i in range(12):
        a=2*pi*i/12;box((.07,.03,.24 if i%3 else .34),(1.03*sin(a),-.33,1.9+1.03*cos(a)),INK,.01,G,(0,a,0))
    h=emp((0,-.37,1.9),(0,R(-55),0),G);box((.11,.05,.7),(0,0,.3),INK,.02,h);h=emp((0,-.41,1.9),(0,R(60),0),G);box((.08,.05,.98),(0,0,.42),BL,.02,h);cyl(.12,.14,(0,-.4,1.9),BR,.03,G,(R(90),0,0))
    for s in(-1,1):cyl(.12,.6,(s*.85,0,.3),INK,.04,G,(0,R(-s*22),0));ball(.42,(s*.85,0,3.42),BR,G,(1,1,.8))
    cyl(.07,.4,(0,0,3.55),BR,.02,G);ball(.14,(0,0,3.8),BR,G)
    for i,(x,y,m,r) in enumerate([(2.2,-.5,YE,.1),(2.25,-.45,BL,-.05),(2.2,-.5,IV,.15)]):
        g=emp((x,y,.09+i*.19),(0,0,r),G);box((1.6,1.15,.16),(0,0,0),m,.05,g)
    box((.9,.1,.012),(2.1,-.3,.565),INK,.003,G,(0,0,.15));box((.6,.1,.012),(1.99,-.56,.565),RD,.003,G,(0,0,.15))
    cam.update(tgt=(.55,0,1.85),span=6.6,el=16,az=20)
if name=='key':
    key((-1.5,0,1.25),(0,R(-14),R(-10)),1.5,G).rotation_euler.x=R(4)
    cyl(1.0,.5,(-1.75,.03,1.2),RD if out.endswith('c') else IV,.1,G,(0,R(76),R(-10)))
    cam.update(tgt=(.3,0,1.3),span=6.2,el=12,az=12)
if name=='erp':
    random.seed(2);GR=mat('gr','#8d8a86',.6,0,.1);GD=mat('gd','#6f6c69',.6,0,.1)
    box((6.8,3.2,.3),(.1,0,-.15),IV,.12,G)
    o=emp((-1.9,.2,0),(0,R(-5),0),G);box((1.7,1.7,2.5),(0,0,1.3),GR,.05,o)
    for i in range(3):
        dy=[-.1,-.62,-.3][i];box((1.45,1.5,.66),(0,-.13+dy*.8,.52+i*.78),GD,.04,o);box((.5,.08,.1),(0,-.93+dy*.8,.55+i*.78),ST,.03,o)
    n=emp((1.85,.2,0),(0,0,0),G);box((2.3,1.8,3.7),(0,0,1.85),BL,.14,n)
    for i in range(4):
        for c in range(2):
            m=[YE,IV,RD,YE,IV,YE,YE,IV][i*2+c];dy=-.5 if (i,c)==(2,0) else 0
            box((.98,1.6,.76),(-.53+c*1.06,-.16+dy,.5+i*.88),m,.07,n);box((.4,.09,.1),(-.53+c*1.06,-1.0+dy,.55+i*.88),BR,.03,n)
    for i,(x,z,a,b) in enumerate([(-1.75,3.15,-20,10),(-1.0,3.75,15,-25),(-.15,3.75,-12,20),(.55,3.2,20,-10)]):
        g=emp((x,-.75,z),(R(72),R(a),R(b)),G);box((.8,1.05,.04),(0,0,0),PAP if i%2 else KR,.01,g)
        for r in range(4):box((.5-.12*(r%2),.06,.012),(-.03,.3-r*.2,.024),INK if i%2 else IV,.003,g)
    key((3.0,.2,1.9),(0,0,0),.85,G).rotation_euler.x=R(20)
    cam.update(tgt=(.55,0,1.95),span=8.6,el=16,az=18)
# floor catcher, light, camera
zs=min((o.matrix_world@Vector(c)).z for o in (bpy.context.view_layer.update() or S.objects) if o.type in('MESH','CURVE') for c in o.bound_box)
if name=='order':zs=-.3
bpy.ops.mesh.primitive_plane_add(size=200,location=(0,0,zs));bpy.context.object.is_shadow_catcher=True
def area(loc,sz,e,col=(1,1,1)):
    l=bpy.data.lights.new('l','AREA');l.size=sz;l.energy=e;l.color=col;o=bpy.data.objects.new('l',l);C.objects.link(o);o.location=loc;o.rotation_euler=(Vector((0,0,1))-Vector(loc)).to_track_quat('-Z','Y').to_euler()
area((-9,-9,13),5,2050,(1,.96,.9));area((11,-4,7),6,500,(.9,.95,1));area((2,10,9),6,260)
w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;nt=w.node_tree;bg=nt.nodes['Background']
tc=nt.nodes.new('ShaderNodeTexCoord');sp=nt.nodes.new('ShaderNodeSeparateXYZ');rp=nt.nodes.new('ShaderNodeValToRGB')
nt.links.new(tc.outputs['Generated'],sp.inputs[0]);mp=nt.nodes.new('ShaderNodeMapRange');mp.inputs[1].default_value=-1;nt.links.new(sp.outputs[2],mp.inputs[0]);nt.links.new(mp.outputs[0],rp.inputs[0]);nt.links.new(rp.outputs[0],bg.inputs[0])
e=rp.color_ramp.elements;e[0].color=(.32,.26,.22,1);e[1].color=(1,1,1,1);e[0].position=.4;e[1].position=.62;bg.inputs[1].default_value=.62
c=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',c);C.objects.link(co);S.camera=co
az,el=R(cam['az']),R(cam['el']);t=Vector(cam['tgt']);d=cam['dist']+cam['span'];co.location=t+Vector((sin(az)*cos(el),-cos(az)*cos(el),sin(el)))*d
co.rotation_euler=(t-co.location).to_track_quat('-Z','Y').to_euler();c.sensor_width=36;c.lens=36*d/cam['span']
S.render.engine='CYCLES';cy=S.cycles;cy.samples=SPP;cy.use_denoising=True;cy.denoiser='OPENIMAGEDENOISE';cy.max_bounces=4 if SPP>20 else 3;cy.denoising_prefilter='ACCURATE' if SPP>20 else 'FAST';cy.denoising_quality='HIGH' if SPP>20 else 'FAST';cy.caustics_reflective=False;cy.caustics_refractive=False;cy.use_adaptive_sampling=True;cy.adaptive_threshold=.04;cy.seed=1
S.render.use_persistent_data=True;S.render.film_transparent=True;S.view_settings.view_transform='Standard';S.render.resolution_x=W;S.render.resolution_y=H
S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGBA';S.render.image_settings.compression=15
fs=range(N) if frames=='all' else [int(x) for x in frames.split(',')]
for f in fs:
    upd(f/N);S.render.filepath=f'{out}_{f:02d}.png';bpy.ops.render.render(write_still=True)
