"""Сцены «Третьей смены»: стол ночью, работа идёт без людей, утром сквозь окно приходит солнце.
night3d.py night|w_mark|w_task|w_plan|w_erp ширина высота сэмплы кадры|all префикс [число кадров]"""
import os,sys
HERE=os.path.dirname(os.path.abspath(__file__))
src=open(os.path.join(HERE,'work3d.py')).read()
exec(src[:src.index("# floor catcher, light, camera")])
night=name=='night'
def bars(p,sun_c,dist,az,el,pw,ph,nx,nz,gap):
    "окно: стена с проёмами между солнцем и столом, в кадр не попадает"
    a=R(az);h=Vector((cos(a),sin(a),0));g=emp(Vector(sun_c)+h*dist+Vector((0,0,dist*math.tan(R(el)))),(0,0,a+pi/2),p)
    w=nx*pw+(nx-1)*gap;t=nz*ph+(nz-1)*gap;m=mat('wall','#000000',1,0,0);L=[]
    L+=[box((40,.1,30),(0,0,t/2+15),m,0,g),box((40,.1,30),(0,0,-t/2-15),m,0,g),box((30,.1,t+.2),(w/2+15,0,0),m,0,g),box((30,.1,t+.2),(-w/2-15,0,0),m,0,g)]
    L+=[box((gap,.1,t+.2),(-w/2+pw*(i+1)+gap*(i+.5),0,0),m,0,g) for i in range(nx-1)]+[box((w+.2,.1,gap),(0,0,-t/2+ph*(i+1)+gap*(i+.5)),m,0,g) for i in range(nz-1)]
    for o in L:o.visible_camera=o.visible_glossy=o.visible_diffuse=False
def lamp(kind,loc,e,col,tgt=(0,0,0),**k):
    l=bpy.data.lights.new('l',kind);l.energy=e;l.color=col
    for q,v in k.items():setattr(l,q,v)
    o=bpy.data.objects.new('l',l);C.objects.link(o);o.location=loc;o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler();o.visible_glossy=False;return l
def sun(tgt,az,el,e):
    a,b=R(az),R(el);d=Vector((cos(a)*cos(b),sin(a)*cos(b),sin(b)))
    return lamp('SUN',Vector(tgt)+d*30,e,(1,.80,.58),tgt,angle=R(.9))
w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;bg=w.node_tree.nodes['Background']
if night:
    TB=mat('tb','#2e3235',.48,0,.12);LN=mat('ln','#4a4f53',.6,0,0);TX=mat('tx','#8d9396',.6,0,0);OE=mat('oe','#ef4a1d',.5,0,0,2.2)
    random.seed(5);cx=[2.1,4.45,6.8,9.15];ry=[1.75,-.2,-2.15];CH=1.72;cnt=[0]*4;it=[];sc=.9
    for c in range(4):
        text(['Заказы','План','Сырьё','Отгрузка'][c],.34,(cx[c]-1.03,3.35,.004),TX,G)
        for y in ry:
            for s in(-1,1):box((2.1,.018,.004),(cx[c],y+s*.81,.002),LN,0,G);box((.018,1.62,.004),(cx[c]+s*1.05,y,.002),LN,0,G)
    order=[7,2,10,5,0,8,3,11,6,1,9,4]
    for z,i in enumerate(reversed(order)):
        k,t,c,h=CARDS[i];g=card(k,t,G,2.3,CH);g.scale=(sc,)*3
        for j,wq in enumerate((.66,.74,.4)):box((2.3*wq,.035,.004),(-1.01+2.3*wq/2,CH/2-1.06-j*.13,.041),CO,0,g)
        q=box((.17,.17,.02),(.93,CH/2-.2,.045),OE,0,g);r=cnt[c];cnt[c]+=1
        a=z*2.4;rad=.35+.95*(z%4)/3
        st=((-1.0+.8*rad*cos(a),-.3+rad*1.35*sin(a),.06+z*.085),(random.uniform(-.05,.05),random.uniform(-.05,.05),random.uniform(-.9,.9)))
        n=order.index(i);l=bpy.data.lights.new('p','POINT');l.color=(1,.27,.07);l.shadow_soft_size=.5;lo=bpy.data.objects.new('p',l);C.objects.link(lo)
        it.append((g,st,((cx[c],ry[r],.05),(0,0,0)),.08+n*.052,q,l,lo))
    room=lamp('AREA',(1,-3,13),0,(1,.93,.82),(2,0,0),size=7);moon=lamp('AREA',(-9,9,9),0,(.55,.7,1),(2,0,0),size=5)
    sn=sun((5.6,-.2,0),31,30,0);bars(None,(5.6,-.2,0),14,31,30,3.5,2.7,3,2,.34)
    def upd(u):
        t=u*N/(N-1)
        for g,s_,e_,d,q,l,lo in it:
            k=ease((t-d)/.2);g.location=[a+(b-a)*k for a,b in zip(s_[0],e_[0])];g.location.z+=sin(pi*k)*1.15
            g.rotation_euler=[a+(b-a)*k for a,b in zip(s_[1],e_[1])]
            q.scale=(1,1,1) if k>.5 else (.001,)*3
            l.energy=80*sin(pi*k)**.7 if 0<k<1 else 0;lo.location=(g.location.x,g.location.y-.1,max(.12,g.location.z-.45))
        off=1-ease(t/.13);day=ease((t-.76)/.24)
        room.energy=1500*off;moon.energy=560*(1-.4*day);sn.energy=8.5*day;bg.inputs[0].default_value=(.42+.3*day,.52+.2*day,.72,1);bg.inputs[1].default_value=.075+.1*off+.16*day
    cam.update(tgt=(-.1,.05,0),span=22.4,el=56,az=0,dist=20);zs=-.001
else:
    TB=mat('tb','#2b2e31',.5,0,.12);bpy.context.view_layer.update()
    zs=min((o.matrix_world@Vector(c)).z for o in S.objects if o.type in('MESH','CURVE') for c in o.bound_box)
    lamp('AREA',(-8,-8,11),620,(.62,.75,1),size=6);lamp('AREA',(3,-9,10),380,(1,.95,.9),size=6);az=38
    sun((0,0,.6),az,33,4.6);bars(None,(0,0,.6),15,az,33,4.3,2.9,3,2,.36);bg.inputs[0].default_value=(.6,.7,.85,1);bg.inputs[1].default_value=.3
bpy.ops.mesh.primitive_plane_add(size=400,location=(0,0,zs));bpy.context.object.data.materials.append(TB)
c=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',c);C.objects.link(co);S.camera=co
az,el=R(cam['az']),R(cam['el']);t=Vector(cam['tgt']);d=cam['dist']+cam['span'];co.location=t+Vector((sin(az)*cos(el),-cos(az)*cos(el),sin(el)))*d
co.rotation_euler=(t-co.location).to_track_quat('-Z','Y').to_euler();c.sensor_width=36;c.lens=36*d/cam['span'];c.clip_end=500
S.render.engine='CYCLES';cy=S.cycles;cy.samples=SPP;cy.use_denoising=True;cy.denoiser='OPENIMAGEDENOISE';cy.max_bounces=4;cy.caustics_reflective=False;cy.caustics_refractive=False;cy.use_adaptive_sampling=True;cy.adaptive_threshold=.03;cy.seed=1
S.render.use_persistent_data=True;S.view_settings.view_transform='AgX' if 0 else 'Standard';S.render.resolution_x=int(sys.argv[2]);S.render.resolution_y=H
S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB'
for f in (range(N) if frames=='all' else [int(x) for x in frames.split(',')]):
    upd(f/N);S.render.filepath=f'{out}_{f:02d}.png';bpy.ops.render.render(write_still=True)
