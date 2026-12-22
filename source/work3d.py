import bpy,sys,math,random
from mathutils import Vector
from math import pi,sin,cos,radians as R
name,W,H,SPP,frames,out=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),sys.argv[5],sys.argv[6]
N=int(sys.argv[7]) if len(sys.argv)>7 else 24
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
W=mat('w','#f6f6f3',.62,0,0);CO=mat('co','#bfc0bc',.7,0,0);GRA=mat('gra','#2a2d2f',.5,0,.1);MID=mat('mid','#8b8e8d',.6,0,0);O=mat('o','#ef4a1d',.5,0,.1);T1=mat('t1','#1d1f20',.7,0,0);LG=mat('lg','#d3d4cf',.65,0,0);KR=mat('kr','#d8d6cf',.75,0,0)
FONT=bpy.data.fonts.load('/home/user/b/golos600.ttf')
IV=W;RD=O;YE=LG;BL=GRA;INK=T1;BR=GRA;ST=MID;PAP=W;GL=LG;PK=LG;DB=GRA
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

G=emp();cam=dict(az=24,el=22,dist=24,tgt=(0,0,1.4),span=9)
def upd(f):pass
def text(t,size,loc,m,p,rot=(0,0,0),al='LEFT'):
    c=bpy.data.curves.new('t','FONT');c.body=t;c.font=FONT;c.size=size;c.extrude=.002;c.align_x=al;c.align_y='TOP'
    o=bpy.data.objects.new('t',c);add(o,m,p);o.location=loc;o.rotation_euler=rot;return o
def card(kind,title,p=None,w=2.3,h=1.12,hot=False,th=.075):
    "lies in XY, text facing +Z"
    g=emp(p=p);box((w,h,th),(0,0,0),O if hot else W,.018,g);z=th/2+.003
    text(kind,.15,(-w/2+.14,h/2-.13,z),W if hot else MID,g);text(title,.215,(-w/2+.14,h/2-.42,z),W if hot else T1,g)
    for i,q in enumerate((.72,.46)):box((w*q,.035,.004),(-w/2+.14+w*q/2,h/2-.8-i*.13,z),(W if hot else CO),0,g)
    return g
def ease(k):k=max(0,min(1,k));return k*k*k*(k*(6*k-15)+10)
CARDS=[('Почта','Заказ изменён',0,1),('Чат','Где накладная?',3,0),('Таблица','Остатки_новая.xlsx',2,0),('Звонок','Срочно, до пятницы',0,0),('Таблица','План_v7.xlsx',1,1),('Чат','Кто выйдет в смену?',1,0),('Почта','Счёт на сырьё',2,0),('Бумага','Акт сверки',3,0),('Чат','Не хватает плёнки',2,1),('Почта','Новая заявка',0,0),('Таблица','Отгрузки_март.xlsx',3,0),('Бумага','Сменное задание',1,0)]
if name=='flow':
    random.seed(11);it=[];cnt=[0]*4;cx=[-4.05,-1.35,1.35,4.05]
    base_=[];
    for c in range(4):
        b=box((2.5,4.7,.1),(cx[c],-.1,.0),LG,.02,G);t=text(['Заказы','План','Сырьё','Отгрузка'][c],.3,(cx[c]-1.13,2.1,.056),T1,G);base_.append((b,t))
    lines=[]
    for c in range(3):
        l=box((1,.07,.07),(0,0,0),O,.01,G);lines.append((l,cx[c]+1.25,cx[c+1]-1.25))
    dot=cyl(.17,.1,(0,0,.14),O,.02,G)
    for i,(k,t,c,h) in enumerate(CARDS):
        g=card(k,t,G);hot=None
        if h:
            hot=box((2.3,1.12,.02),(0,0,-.05),O,.01,g)
        r=cnt[c];cnt[c]+=1
        a=i*2.4+.5;rad=1.0+2.9*((i*7)%12)/12
        st=((rad*1.36*cos(a),rad*.78*sin(a)+.1,.35+(i%6)*.42),(random.uniform(-.28,.28),random.uniform(-.28,.28),random.uniform(-.75,.75)))
        en=((cx[c],1.05-r*1.3,.11),(0,0,0))
        flag=box((.09,1.12,.085),(-1.105,0,.001),O,.005,g) if h else None
        it.append((g,st,en,.05+((i*5)%12)/12*.32))
    def upd(u):
        t=u*N/(N-1)
        for g,s_,e_,d in it:
            k=ease((t-d)/.5)
            g.location=[a+(b-a)*k for a,b in zip(s_[0],e_[0])];g.location.z+=sin(pi*k)*.5
            g.rotation_euler=[a+(b-a)*k for a,b in zip(s_[1],e_[1])]
        b=ease((t-.05)/.4)
        for q,(o,tx) in enumerate(base_):
            o.scale=(1,max(.001,b),1);tx.scale=(b+.001,)*3;o.location.z=0 if b>.01 else -5;tx.location.z=.056 if b>.01 else -5
        L=ease((t-.72)/.26)
        for q,(l,x0,x1) in enumerate(lines):
            k=max(.001,min(1,L*3-q));l.scale=(k*.2,1,1);l.location=(x0+k*.1,-1.0+.55*0,.07) if k>.01 else (0,0,-5)
        dot.location=(cx[0]-1.0,0,-5)
    cam.update(tgt=(0,-.05,.35),span=12.6,el=54,az=9)
if name=='w_mark':
    belt(-5.2,5.2,0,1.0,1.5,G,0,m=GRA,legs=False,rail=CO)
    for x in(-3.6,3.6):box((.3,1.2,.62),(x,0,.31),CO,.02,G)
    random.seed(7)
    for q in range(5):
        x=-4.0+q*1.95;g=emp((x,0,1.0),(0,0,0),G);box((1.25,1.25,1.2),(0,0,.6),W if q!=2 else W,.025,g);box((1.26,.26,1.21),(0,.12,.6),LG,.01,g)
        box((.72,.02,.72),(-.12,-.63,.6),PAP,.004,g)
        for i in range(12):
            for j in range(12):
                if i==0 or j==0 or(i==11 and j%2==0)or(j==11 and i%2==1)or(0<i<11 and 0<j<11 and random.random()<.5):box((.052,.012,.052),(-.12-.286+i*.052,-.643,.6-.286+j*.052),T1,0,g)
    for y in(-1.05,1.05):box((.16,.16,3.3),(-.1,y,1.65),GRA,.02,G)
    box((.5,2.26,.34),(-.1,0,3.3),GRA,.04,G);box((.3,.5,.28),(-.1,-.75,3.02),GRA,.03,G)
    box((.03,.02,1.16),(-.1,-.665,1.6),O,0,G);box((.62,.9,.05),(-.1,-.0,2.225),O,0,G)
    cam.update(tgt=(0,0,1.55),span=11.2,el=22,az=30)
if name=='w_task':
    box((9.0,5.4,.12),(0,0,-.06),LG,.03,G)
    cols=[('Новые',[('Заявка 214','Не печатает касса'),('Заявка 215','Доступ сотруднику'),('Заявка 216','Вопрос по счёту')]),('В работе',[('Заявка 209','Настроить обмен'),('Заявка 211','Отчёт за месяц')]),('Готово',[('Заявка 203','Акт отправлен'),('Заявка 205','Акт отправлен'),('Заявка 207','Акт отправлен')])]
    for c,(t,cs) in enumerate(cols):
        x=-2.9+c*2.9;text(t,.3,(x-1.2,2.42,.005),T1,G)
        for r,(k,q) in enumerate(cs):
            hot=(c,r)==(1,0);g=card(k,q,G,2.45,1.22,hot);g.location=(x,1.25-r*1.45-(.22 if hot else 0),.05+(.3 if hot else 0));g.rotation_euler=(0,0,R(-4) if hot else 0)
            if c==1:
                box((2.1,.09,.012),(0,-.42,.045),CO if not hot else GRA,0,g);box((2.1*[.62,.35][r],.092,.016),(-1.05+1.05*[.62,.35][r],-.42,.047),GRA if not hot else W,0,g)
    cam.update(tgt=(0,0,.1),span=10.4,el=50,az=14)
if name=='w_plan':
    box((9.6,5.4,.12),(0,0,-.06),LG,.03,G)
    for i,d in enumerate(['Пн','Вт','Ср','Чт','Пт']):
        x=-2.75+i*1.5;text(d,.28,(x+.1,2.45,.005),MID,G);box((.02,4.5,.012),(x,-.2,.003),CO,0,G)
    rows=[('Заказы',[(0,1.2,W),(1.6,1.5,O),(3.5,1.3,W)]),('Сырьё',[(0,1.8,GRA),(2.1,1.1,W),(3.5,1.4,GRA)]),('Выпуск',[(.6,1.6,W),(2.5,1.7,GRA)]),('Смены',[(.6,2.1,GRA),(3.0,1.9,W)]),('Отгрузка',[(1.7,1.0,W),(3.9,1.05,GRA)])]
    for r,(t,bs) in enumerate(rows):
        y=1.6-r*.88;text(t,.25,(-4.55,y+.13,.005),T1,G)
        for a,w,m in bs:
            hot=m is O;box((w*1.5-.08,.56,.2 if not hot else .3),(-2.75+a*1.5+w*.75,y,.1 if not hot else .55),m,.03,G)
    # knock-on links from the moved order
    px=-2.75+1.6*1.5+1.5*.75
    box((.05,3.5,.05),(px,-.15,.3),O,0,G);
    for r in(1,2,3,4):cyl(.1,.1,(px,1.6-r*.88,.3),O,.01,G)
    cam.update(tgt=(-.0,0,.1),span=10.8,el=50,az=14)
if name=='w_erp':
    box((9.0,3.6,.12),(0,0,-.06),LG,.03,G)
    o=emp((-2.9,.1,0),(0,0,0),G);box((2.1,2.1,3.0),(0,0,1.5),GRA,.03,o)
    for i in range(7):box((1.7,.05,.06),(0,-1.05,.5+i*.33),T1,0,o)
    for i in range(3):
        for c in range(3):
            x=1.35+c*1.12;z=.52+i*1.04;hot=(i,c)==(1,0);yy=-.75 if hot else .1
            box((1.04,2.0,.96),(x,yy,z),O if hot else W,.025,G);box((.5,.03,.05),(x,yy-1.01,z+.28),W if hot else MID,0,G)
    for i in range(4):
        g=card('',['Заказы','Склад','Цены','Партии'][i],G,1.25,.86,False,.04);g.location=(-1.62+i*.62,-1.15-.12*(i%2),[2.75,2.95,2.75,2.2][i]-.0);g.rotation_euler=(R(72),R([-14,-4,8,20][i]),R(4))
    cam.update(tgt=(.1,0,1.45),span=10.2,el=20,az=24)
if name=='w_park':
    box((10.4,6.4,.12),(0,0,-.06),LG,.03,G)
    def car(x,y,m,rz=0):
        g=emp((x,y,0),(0,0,rz),G);box((.78,1.62,.3),(0,0,.31),m,.09,g,s=5) if 0 else box((.78,1.62,.3),(0,0,.31),m,.09,g)
        box((.66,.86,.25),(0,-.08,.56),GRA if m is not GRA else T1,.09,g);box((.6,.62,.03),(0,-.08,.69),m,.012,g)
        for a in(-.36,.36):
            for b in(-.5,.5):cyl(.15,.1,(a,b,.15),T1,.02,g,(0,R(90),0),32)
        return g
    xs=[-4.2+i*1.15 for i in range(7)];full=[(0,0),(1,0),(3,0),(4,0),(6,0),(0,1),(2,1),(3,1),(5,1)];cols=[W,GRA,W,W,MID,GRA,W,W,GRA]
    for r,y in enumerate((1.95,-1.95)):
        for i in range(8):box((.035,1.9,.008),(-4.775+i*1.15,y,.004),W,0,G)
        box((8.05,.035,.008),(-.75,y+(.95 if r==0 else -.95),.004),W,0,G)
    for (i,r),m in zip(full,cols):car(xs[i],(1.95,-1.95)[r],m,pi*(r==1))
    # свободные места отмечены, туда же ведёт путь
    for i,r in((2,0),(5,0),(1,1),(4,1),(6,1)):box((.3,.3,.012),(xs[i],(1.95,-1.95)[r],.006),CO,.004,G)
    tx=xs[5];box((.3,.3,.02),(tx,1.95,.012),O,.004,G);box((3.0,.06,.02),(tx+1.5+.0,-.0,.012),O,0,G);box((.06,1.75,.02),(tx,.86,.012),O,0,G)
    car(3.55,0,O,R(90));
    for y in(-1.0,1.0):box((.22,.22,.95),(4.55,y,.475),GRA,.03,G)
    b=emp((4.55,-1.0,.85),(R(52),0,0),G);box((.09,1.9,.09),(0,.95,0),W,.02,b)
    for k in range(3):box((.095,.2,.095),(0,.45+k*.55,0),O,.01,b)
    p=emp((3.45,2.55,0),(0,0,R(-6)),G);box((.12,.12,1.5),(0,.1,.75),GRA,.02,p);box((2.2,.14,1.05),(0,0,1.75),GRA,.04,p)
    text('Свободно',.3,(-.9,-.075,2.15),W,p,(R(90),0,0));text('5',.62,(-.9,-.075,1.8),O,p,(R(90),0,0))
    for i in range(4):box((.17,.02,.3 if i<3 else .3),(.05+i*.24,-.075,1.6),W if i<3 else MID,0,p) if 0 else None
    cam.update(tgt=(.1,.1,.35),span=12.4,el=43,az=18)
if name=='w_event':
    box((10.2,5.6,.12),(0,0,-.06),LG,.03,G)
    def photo(p,w=1.5,h=1.05,k=0,th=.05,frame=W):
        g=emp(p=p);box((w,h,th),(0,0,0),frame,.014,g);z=th/2+.004;box((w-.16,h-.16,.006),(0,0,z),[MID,CO,GRA][k%3],0,g)
        cyl(.09*w/1.5,.004,(w*.24,h*.17,z+.005),W,0,g,n=32)
        a=w-.16;b=(h-.16)/2;poly([(-a/2,-b),(a*.18,-b),(-a*.16,b*.35)],.004,T1 if k%3!=2 else MID,0,g,(0,0,z+.007),(R(-90),0,0)) if 0 else None
        mesh([(-a/2,-b,0),(a*.22,-b,0),(-a*.14,b*.3,0)],[(0,1,2)],T1 if k%3!=2 else MID,0,g,(0,0,z+.006));mesh([(-a*.1,-b,0),(a/2,-b,0),(a*.2,b*-.05,0)],[(0,1,2)],GRA if k%3!=2 else CO,0,g,(0,0,z+.008))
        return g
    random.seed(4)
    for i in range(6):
        g=photo(G,1.9,1.35,i);g.location=(-3.35+random.uniform(-.28,.28),random.uniform(-.35,.35),.05+i*.075);g.rotation_euler=(0,0,random.uniform(-.45,.45) if i<5 else R(-7))
    ys=[1.75,0,-1.75];xs=[1.15,2.95,4.35]
    box((.06,3.5,.03),(-.75,0,.02),O,0,G);box((1.35,.06,.03),(-1.4,0,.02),O,0,G)
    for y in ys:box((5.0,.06,.03),(1.75,y,.02),O,0,G)
    for r,y in enumerate(ys):
        for c,x in enumerate((.55,2.4,4.25)):
            g=emp((x,y,.1),(0,0,0),G);box((.86,1.52,.12),(0,0,0),GRA,.05,g);box((.74,1.36,.012),(0,0,.062),W,.02,g)
            q=photo(g,.66,.5,r+c,.012,W);q.location=(0,.36,.074)
            for j,wq in enumerate((.5,.56,.34)):box((wq,.03,.004),(-.29+wq/2,-.06-j*.12,.071),CO,0,g)
            box((.2,.09,.01),(-.19,-.53,.072),O,.004,g)
    fl=photo(G,1.0,.72,1);fl.location=(-.75,.0,.75);fl.rotation_euler=(R(8),R(-10),R(-12))
    cam.update(tgt=(.1,0,.1),span=11.8,el=50,az=14)
if name=='w_desk':
    # одно окно браузера: сервисы стоят в нём плитками, последнюю ставят на место; то же самое в телефоне
    box((10.6,6.0,.12),(0,0,-.06),LG,.03,G)
    box((7.5,5.3,.16),(-1.2,0,.08),GRA,.08,G);z=.163
    for i in range(3):cyl(.075,.012,(-4.6+i*.26,2.33,z),O if i==0 else MID,0,G,n=32)
    box((4.6,.3,.012),(-1.0,2.33,z),T1,.004,G);box((1.7,.035,.006),(-2.3,2.33,z+.008),MID,0,G)
    T=['Задачи','Документы','Клиенты','Календарь','Общий чат','Доступы']
    for i,t in enumerate(T):
        x=-3.6+(i%3)*2.4;y=.93-(i//3)*2.2;hot=i==2
        if hot:box((2.2,2.0,.012),(x,y,z),T1,.004,G)
        g=emp((x+(.22 if hot else 0),y+(.12 if hot else 0),z+(.75 if hot else .05)),(R(5) if hot else 0,R(-5) if hot else 0,R(-5) if hot else 0),G)
        box((2.2,2.0,.09),(0,0,0),O if hot else W,.02,g);k=.048;A,B=(W,W) if hot else (GRA,CO)
        text(t,.27,(-.93,.84,k),W if hot else T1,g)
        if i==0:
            for j,q in enumerate((1.2,.95,1.3)):box((.17,.17,.01),(-.84,.18-j*.36,k),O if j==0 else CO,0,g);box((q,.05,.006),(-.62+q/2,.18-j*.36,k),B,0,g)
        if i==1:
            for j in range(3):box((.52,.7,.012+j*.012),(-.62+j*.6,-.32,k),[GRA,MID,CO][j],0,g)
        if i==2:
            for j in range(3):cyl(.13,.012,(-.8,.16-j*.38,k),W,0,g,n=32);box((1.2-.2*j,.05,.006),(-.5+(1.2-.2*j)/2,.16-j*.38,k),W,0,g)
        if i==3:
            for a in range(5):
                for b in range(3):box((.27,.24,.01),(-.78+a*.38,.12-b*.36,k),O if (a,b)==(3,1) else (GRA if (a+b*2)%4==0 else CO),0,g)
        if i==4:
            box((1.15,.34,.012),(-.35,.1,k),CO,0,g);box((1.15,.34,.012),(.35,-.34,k),GRA,0,g);box((.6,.2,.012),(-.62,-.72,k),CO,0,g)
        if i==5:
            for j in range(3):box((.9-.15*j,.05,.006),(-.93+(.9-.15*j)/2,.16-j*.38,k),B,0,g);box((.42,.2,.01),(.68,.16-j*.38,k),GRA if j<2 else CO,0,g);cyl(.075,.014,(.68+(.1 if j<2 else -.1),.16-j*.38,k+.004),W,0,g,n=32)
    # справа то, за что больше не платят
    for i,(dx,dy,r) in enumerate(((-.1,.12,9),(.1,-.1,-7),(0,0,3))):
        g=emp((3.95+dx,-.75+dy,.05+i*.1),(0,0,R(r)),G);box((2.05,1.85,.09),(0,0,0),[MID,CO,CO][i],.02,g)
        if i==2:
            text('Отключили',.27,(-.86,.76,.048),T1,g)
            for j,q in enumerate((1.2,.9,1.3)):box((q,.05,.006),(-.86+q/2,.1-j*.34,.048),MID,0,g)
    cam.update(tgt=(-.05,0,.1),span=12.0,el=52,az=14)
# floor catcher, light, camera
zs=min((o.matrix_world@Vector(c)).z for o in (bpy.context.view_layer.update() or S.objects) if o.type in('MESH','CURVE') for c in o.bound_box)
if name=='flow':zs=-.055
bpy.ops.mesh.primitive_plane_add(size=200,location=(0,0,zs));bpy.context.object.is_shadow_catcher=True
def area(loc,sz,e,col=(1,1,1)):
    l=bpy.data.lights.new('l','AREA');l.size=sz;l.energy=e;l.color=col;o=bpy.data.objects.new('l',l);C.objects.link(o);o.location=loc;o.rotation_euler=(Vector((0,0,1))-Vector(loc)).to_track_quat('-Z','Y').to_euler()
area((-9,-9,13),6,1900,(1,.985,.96));area((11,-4,7),6,500,(.9,.95,1));area((2,10,9),6,260)
w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;nt=w.node_tree;bg=nt.nodes['Background']
tc=nt.nodes.new('ShaderNodeTexCoord');sp=nt.nodes.new('ShaderNodeSeparateXYZ');rp=nt.nodes.new('ShaderNodeValToRGB')
nt.links.new(tc.outputs['Generated'],sp.inputs[0]);mp=nt.nodes.new('ShaderNodeMapRange');mp.inputs[1].default_value=-1;nt.links.new(sp.outputs[2],mp.inputs[0]);nt.links.new(mp.outputs[0],rp.inputs[0]);nt.links.new(rp.outputs[0],bg.inputs[0])
e=rp.color_ramp.elements;e[0].color=(.42,.42,.42,1);e[1].color=(1,1,1,1);e[0].position=.4;e[1].position=.62;bg.inputs[1].default_value=.62
c=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',c);C.objects.link(co);S.camera=co
az,el=R(cam['az']),R(cam['el']);t=Vector(cam['tgt']);d=cam['dist']+cam['span'];co.location=t+Vector((sin(az)*cos(el),-cos(az)*cos(el),sin(el)))*d
co.rotation_euler=(t-co.location).to_track_quat('-Z','Y').to_euler();c.sensor_width=36;c.lens=36*d/cam['span']
S.render.engine='CYCLES';cy=S.cycles;cy.samples=SPP;cy.use_denoising=True;cy.denoiser='OPENIMAGEDENOISE';cy.max_bounces=4 if SPP>20 else 3;cy.denoising_prefilter='ACCURATE' if SPP>20 else 'FAST';cy.denoising_quality='HIGH' if SPP>20 else 'FAST';cy.caustics_reflective=False;cy.caustics_refractive=False;cy.use_adaptive_sampling=True;cy.adaptive_threshold=.04;cy.seed=1
S.render.use_persistent_data=True;S.render.film_transparent=True;S.view_settings.view_transform='Standard';S.view_settings.exposure=-.3;S.render.resolution_x=int(sys.argv[2]);S.render.resolution_y=H
S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGBA';S.render.image_settings.compression=15
fs=range(N) if frames=='all' else [int(x) for x in frames.split(',')]
for f in fs:
    upd(f/N);S.render.filepath=f'{out}_{f:02d}.png';bpy.ops.render.render(write_still=True)
