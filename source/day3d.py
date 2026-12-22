"""Сцены «Третьей смены»: стол, где работа идёт круглые сутки.
day3d.py day|w_mark|w_task|w_plan|w_erp ширина высота сэмплы кадры|all префикс [число кадров]"""
import os,sys
HERE=os.path.dirname(os.path.abspath(__file__))
src=open(os.path.join(HERE,'work3d.py')).read()
exec(src[:src.index("# floor catcher, light, camera")])
day_=name=='day'
def lamp(kind,loc,e,col,tgt=(0,0,0),**k):
    l=bpy.data.lights.new('l',kind);l.energy=e;l.color=col
    for q,v in k.items():setattr(l,q,v)
    o=bpy.data.objects.new('l',l);C.objects.link(o);o.location=loc;o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler();o.visible_glossy=False;return l
def sun(tgt,az,el,e,col=(1,.80,.58)):
    a,b=R(az),R(el);d=Vector((cos(a)*cos(b),sin(a)*cos(b),sin(b)))
    return lamp('SUN',Vector(tgt)+d*30,e,col,tgt,angle=R(9))
w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;bg=w.node_tree.nodes['Background']
if day_:
    TB=mat('tb','#2e3235',.48,0,.12);LN=mat('ln','#4a4f53',.6,0,0);TX=mat('tx','#8d9396',.6,0,0);OE=mat('oe','#ef4a1d',.5,0,0,2.2)
    random.seed(5);cx=[2.1,4.45,6.8,9.15];ry=[1.75,-.2,-2.15];CH=1.72;cnt=[0]*4;it=[];sc=.9
    for c in range(4):
        text(['Заказы','План','Сырьё','Отгрузка'][c],.34,(cx[c]-1.03,3.35,.004),TX,G)
        for y in ry:
            for s in(-1,1):box((2.1,.018,.004),(cx[c],y+s*.81,.002),LN,0,G);box((.018,1.62,.004),(cx[c]+s*1.05,y,.002),LN,0,G)
    order=[7,2,10,5,0,8,3,11,6,1,9,4,12,13]
    CARDS+=[('Почта','Новый заказ',0,0),('Чат','Когда отгрузка?',3,0)]
    late={11:.10,6:.20,1:.30,9:.40,4:.52,12:.86,13:.93}   # когда бумага приходит на стол; остальные лежат с утра
    pile=[12,13]+[i for i in order if i<12]
    for z,i in enumerate(reversed(order)):
        k,t,c,h=CARDS[i];g=card(k,t,G,2.3,CH);g.scale=(sc,)*3;n=order.index(i);new=i>11
        for j,wq in enumerate((.66,.74,.4)):box((2.3*wq,.035,.004),(-1.01+2.3*wq/2,CH/2-1.06-j*.13,.041),CO,0,g)
        q=box((.17,.17,.02),(.93,CH/2-.2,.045),OE,0,g)
        if new:r=0
        else:r=cnt[c];cnt[c]+=1
        a=n*2.4+1;rad=.35+.95*(n%4)/3
        lv=(6-n)*.085 if n<7 else ((n-7)*.085 if not new else (n-12)*.085)
        st=((-1.0+.8*rad*cos(a),-.3+rad*1.2*sin(a),.06+lv),(random.uniform(-.04,.04),random.uniform(-.04,.04),random.uniform(-.8,.8)))
        l=bpy.data.lights.new('p','POINT');l.color=(1,.27,.07);l.shadow_soft_size=.5;lo=bpy.data.objects.new('p',l);C.objects.link(lo)
        it.append((g,st,((cx[c],ry[r],.05),(0,0,0)),None if new else .05+n*.064,q,l,lo,late.get(i)))
    room=lamp('AREA',(1,-3,13),0,(1,.97,.92),(2,0,0),size=8);moon=lamp('AREA',(-9,9,9),0,(.55,.7,1),(2,0,0),size=5)
    dusk=sun((4,0,0),158,20,0,(1,.55,.3));dawn=sun((4,0,0),28,26,0,(1,.80,.58))
    def bump(t,a,b,c,d):return ease((t-a)/(b-a))*(1-ease((t-c)/(d-c)))
    def upd(u):
        t=u*N/(N-1)
        nt=bump(t,.38,.52,.78,.92);dy=1-nt
        for g,s_,e_,d,q,l,lo,ar in it:
            k=ease((t-d)/.17) if d is not None else 0
            g.location=[a+(b-a)*k for a,b in zip(s_[0],e_[0])];g.location.z+=sin(pi*k)*1.15
            g.rotation_euler=[a+(b-a)*k for a,b in zip(s_[1],e_[1])]
            if ar is not None and k==0:
                w_=1-ease((t-ar+.09)/.09);g.location.y+=w_*9;g.location.x-=w_*1.5;g.location.z+=w_*2.5;g.rotation_euler.z+=w_*.7;g.location.y+=60 if w_>.999 else 0
            q.scale=(1,1,1) if k>.5 else (.001,)*3
            l.energy=80*(.12+.88*nt)*sin(pi*k)**.7 if 0<k<1 else 0;lo.location=(g.location.x,g.location.y-.1,max(.12,g.location.z-.45))
        room.energy=1450*dy;moon.energy=560*nt+120;dusk.energy=2.6*bump(t,.22,.38,.42,.52);dawn.energy=2.1*ease((t-.8)/.14)
        bg.inputs[0].default_value=(.42+.3*dy,.52+.2*dy,.72,1);bg.inputs[1].default_value=.075+.16*dy
    cam.update(tgt=(-.1,.05,0),span=22.4,el=56,az=0,dist=20);zs=-.001
else:
    TB=mat('tb','#26292c',.5,0,.12);bpy.context.view_layer.update()
    zs=min((o.matrix_world@Vector(c)).z for o in S.objects if o.type in('MESH','CURVE') for c in o.bound_box)
    lamp('AREA',(-8,-8,12),1150,(.86,.92,1),size=9);lamp('AREA',(9,3,11),1150,(1,.94,.86),size=8);lamp('AREA',(2,-10,8),260,(1,1,1),size=8)
    bg.inputs[0].default_value=(.75,.8,.88,1);bg.inputs[1].default_value=.34
bpy.ops.mesh.primitive_plane_add(size=400,location=(0,0,zs));bpy.context.object.data.materials.append(TB)
c=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',c);C.objects.link(co);S.camera=co
az,el=R(cam['az']),R(cam['el']);t=Vector(cam['tgt']);d=cam['dist']+cam['span'];co.location=t+Vector((sin(az)*cos(el),-cos(az)*cos(el),sin(el)))*d
co.rotation_euler=(t-co.location).to_track_quat('-Z','Y').to_euler();c.sensor_width=36;c.lens=36*d/cam['span'];c.clip_end=500
S.render.engine='CYCLES';cy=S.cycles;cy.samples=SPP;cy.use_denoising=True;cy.denoiser='OPENIMAGEDENOISE';cy.max_bounces=4;cy.caustics_reflective=False;cy.caustics_refractive=False;cy.use_adaptive_sampling=True;cy.adaptive_threshold=.03;cy.seed=1
S.render.use_persistent_data=True;S.view_settings.view_transform='AgX' if 0 else 'Standard';S.render.resolution_x=int(sys.argv[2]);S.render.resolution_y=H
S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB'
for f in (range(N) if frames=='all' else [int(x) for x in frames.split(',')]):
    upd(f/N);S.render.filepath=f'{out}_{f:02d}.png';bpy.ops.render.render(write_still=True)
