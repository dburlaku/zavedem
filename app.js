{
const $=(s,r=document)=>r.querySelector(s),$$=(s,r=document)=>[...r.querySelectorAll(s)];
const calm=matchMedia('(prefers-reduced-motion:reduce)').matches,N=36,pad=n=>String(n).padStart(2,'0');
const nf=new Intl.NumberFormat('ru-RU',{maximumFractionDigits:0});

/* Первый экран: картинка это наш знак, три полосы. Сложены из дел, которые делает компания.
   0 сейчас, две смены вперекос, третьей нет · 1 смотрим, путь одного заказа · 2 считаем, потери вынуты в третью полосу · 3 потери стали работой программ, ночь */
{
  const s=$('#top'),pin=$('.pin2',s),cv=$('canvas',s),g=cv.getContext('2d'),st=$$('.st>*',s),nav=$$('.steps2 a',s),N=16;
  const PATH=[[0,1,'заявка'],[1,4,'сырьё'],[0,7,'план'],[1,10,'смена'],[0,13,'отгрузка']];
  const LOST=[[0,2,'простой','сверка'],[1,2,'переплата','остатки'],[0,5,'списание','заявки'],[1,6,'ожидание','закупка'],[0,9,'переделка','план'],[1,8,'поиск','смены'],[0,12,'звонки','отгрузка'],[1,13,'перенос','отчёты']];
  let seed=29;const rnd=()=>(seed=(seed*16807)%2147483647)/2147483647;
  const B=[];for(let c=0;c<2;c++)for(let n=0;n<N;n++){const l=LOST.findIndex(q=>q[0]===c&&q[1]===n);B.push({c,n,l,dx:c?rnd()*.5-.28:rnd()*.42,a:(rnd()-.5)*.2,len:.72+rnd()*.42,ink:(z=>(c?[136,141,141]:[34,36,37]).map(v=>v+z))((rnd()-.5)*(c?62:26)),ph:rnd()*6})}
  B.sort((a,b)=>(a.l>=0)-(b.l>=0));
  let W,H,X,Y,bw,gap,sh,slim,cur=-1,raf=0,pos=calm?0:-1;
  const E=x=>{x=Math.max(0,Math.min(1,x));return x*x*x*(x*(6*x-15)+10)},mix=(a,b,t)=>a+(b-a)*t,mx3=(a,b,t)=>a.map((v,i)=>mix(v,b[i],t)),rgb=a=>`rgb(${a.map(Math.round)})`;
  const DAY=[236,235,230],EVE=[227,220,208],NIGHT=[24,26,28],HOT=[239,74,29],PALE=[236,235,230],GREY=[150,155,155];
  const size=()=>{const q=Math.min(2,devicePixelRatio||1);W=pin.clientWidth;H=pin.clientHeight;slim=W<=1000;cv.width=W*q;cv.height=H*q;g.setTransform(q,0,0,q,0,0);
    /* края картинки совпадают с сеткой страницы: на широком экране это правая из двух колонок, как у карточек кейсов */
    const edge=parseFloat(getComputedStyle($('header')).paddingLeft),col=Math.max(20,Math.min(36,innerWidth*.024));
    let w,top,bot;if(slim){const c=$('.copy',s);top=c.offsetTop+c.offsetHeight+30;bot=H-66;X=edge;w=W-edge*2}else{top=26;bot=H-26;X=(W+col)/2;w=W-edge-X}
    Y=top;sh=(bot-top)/N;bw=w*.27;gap=w*.095};
  const target=()=>{const b=s.getBoundingClientRect();return Math.max(0,Math.min(3,(64-b.top)/(b.height-pin.offsetHeight)*3))};
  const colX=c=>X+c*(bw+gap);
  const slab=(x,y,l,h,a,c)=>{g.save();g.translate(x+l/2,y+h/2);g.rotate(a);g.fillStyle=c;g.fillRect(-l/2,-h/2,l,h);g.restore()};
  const frame=n=>{raf=0;const to=target();if(pos<0)pos=to;pos+=(to-pos)*(calm?1:.12);if(Math.abs(to-pos)<.001)pos=to;
    const i=Math.min(3,Math.round(pos));if(i!==cur){cur=i;st.forEach((e,j)=>{e.classList.toggle('on',j===i);e.ariaHidden=String(j!==i)});nav.forEach((e,j)=>j===i-1?e.setAttribute('aria-current','step'):e.removeAttribute('aria-current'));document.body.classList.toggle('night',i===3)}
    const p=j=>E((pos-j-.1)/.8),a=p(0),b=p(1),c=p(2),dark=E((pos-2.3)/.4),bg=mx3(mx3(DAY,EVE,b),NIGHT,dark),sky=rgb(bg);
    document.documentElement.style.setProperty('--sky',sky);g.globalAlpha=1;g.fillStyle=sky;g.fillRect(0,0,W,H);
    const see=a*(1-b),fs=slim?Math.min(15,Math.max(12,bw*.125)):Math.min(20,bw*.125);g.textBaseline='middle';
    /* место третьей смены пустует */
    const hole=1-E(b*1.4);if(hole>.01){g.globalAlpha=hole*.5;g.strokeStyle='#8d918f';g.lineWidth=1.5;g.setLineDash([5,7]);g.strokeRect(colX(2),Y,bw,sh*N);g.setLineDash([])}
    g.globalAlpha=1;
    const spot={};
    for(const q of B){const k=1-a*.8-b*.2,wob=calm?0:Math.sin(n/1500+q.ph)*k*3;
      let x=colX(q.c)+q.dx*bw*k+(q.c?wob:Math.abs(wob)),y=Y+q.n*sh,l=mix(bw,bw*q.len,k),h=sh-mix(3,0,c),r=q.a*k,col=mx3(q.ink,q.c?GREY:PALE,dark);
      const on=PATH.findIndex(z=>z[0]===q.c&&z[1]===q.n);
      if(on<0&&q.l<0)col=mx3(col,bg,see*.62);
      if(on>=0){col=mx3(col,HOT,see*E(a*3-on*.35));spot[on]=[x,y+h/2,l]}
      if(q.l<0){/* в конце полосы смыкаются без дыр */
        const up=B.some(z=>z.c===q.c&&z.n===q.n+1&&z.l>=0);if(up)h+=sh*c;slab(x,y,l,h+(c>.98?.6:0),r,rgb(col));continue}
      const o=q.l,m=E(b*1.7-o*.1),ty=Y+(N-1-o)*sh,fy=Y+(7-o)*sh*2,fly=Math.sin(m*Math.PI);
      x=mix(x,colX(2),m);y=mix(mix(y,ty,m),fy,c);l=mix(l,bw,m);h=mix(h,sh*2-3,c);
      col=mx3(mx3(col,bg,see*.62),HOT,E(b*2.4-o*.08));
      if(c>.9&&!calm){const t=(n/900+o)%8;col=mx3(col,[255,150,96],(c-.9)*10*Math.max(0,1-Math.abs(t-1))*.7)}
      slab(x,y,l,h,r*(1-m)+fly*(o%2?.1:-.1),rgb(col));
      g.fillStyle='#1b1d1e';g.font=`550 ${fs}px Golos,Arial,sans-serif`;const was=E((m-.8)*5)*(1-E(c*3)),now=E((c-.6)*2.5),tx=x+Math.max(8,bw*.08);
      if(was>.01){g.globalAlpha=was;g.fillText(LOST[o][2],tx,y+h/2+1)}
      if(now>.01){g.globalAlpha=now;g.fillText(LOST[o][3],tx,y+h/2+1)}
      g.globalAlpha=1}
    /* путь одного заказа, подписи в пустой третьей полосе */
    if(see>.01){g.strokeStyle=rgb(HOT);g.lineWidth=slim?2:2.5;const u=a*5.4;
      PATH.forEach((z,j)=>{const q=spot[j];if(j){const o=spot[j-1],w=Math.max(0,Math.min(1,u-j+.5)),x1=z[0]?o[0]+o[2]:o[0],x2=z[0]?q[0]:q[0]+q[2];g.globalAlpha=see;if(w>0){g.beginPath();g.moveTo(x1,o[1]);g.lineTo(mix(x1,x2,w),mix(o[1],q[1],w));g.stroke()}}
        g.globalAlpha=see*E(u-j)*(1-E(b*3));g.fillStyle='#1d1f20';g.font=`550 ${fs*1.12}px Golos,Arial,sans-serif`;g.fillText(z[2],colX(2)+Math.max(8,bw*.1),q[1]+1)})}
    g.globalAlpha=1;if(pos!==to||(!calm&&(a<.99||c>.9)))go()};
  const go=()=>{if(!raf&&!document.hidden&&!s.closest('[hidden]')&&s.getBoundingClientRect().bottom>0)raf=requestAnimationFrame(frame)};
  nav.forEach((e,i)=>e.onclick=v=>{v.preventDefault();v.stopPropagation();const b=s.getBoundingClientRect();scrollTo({top:scrollY+b.top-64+(b.height-pin.offsetHeight)*(i+1)/3+(i<2?1:-1),behavior:calm?'auto':'smooth'})});
  new ResizeObserver(()=>{size();go()}).observe(pin);/* ниже первого экрана шапка остаётся ночной, даже если к разделу перешли по ссылке */
  const past=()=>{if(s.closest('[hidden]')||s.getBoundingClientRect().bottom>64)return go();if(cur!==-1||!document.body.classList.contains('night')){cur=-1;document.body.classList.add('night');document.documentElement.style.setProperty('--sky',rgb(NIGHT))}};
  addEventListener('scroll',past,{passive:true});addEventListener('hashchange',()=>setTimeout(past));document.addEventListener('visibilitychange',go);
  document.fonts?.ready.then(()=>{size();go()});
}

/* Калькуляторы */
const num=id=>Math.max(0,parseFloat($('#'+id).value.replace(/\s/g,'').replace(',','.'))||0);
const small=()=>{const h=num('c-p')*num('c-h')*52/12;$('#c-out').innerHTML=`<strong>${nf.format(h*num('c-r'))}\u00a0₽</strong>уходит в\u00a0месяц, это ${nf.format(h)}\u00a0ч.<br>За\u00a0год ${nf.format(h*12*num('c-r'))}\u00a0₽`};
const med=()=>{const a=[['Списания',num('m-w')],['Срочные закупки',num('m-u')],['Простои',num('m-h')*num('m-c')]],s=a.reduce((x,y)=>x+y[1],0),m=Math.max(...a.map(x=>x[1]),1);
  $('#m-out').innerHTML=`Теряете в месяц<strong>${nf.format(s)} ₽</strong>${a.map(([n,v])=>`<div class="bar${v===m?' top':''}"><span>${n}</span><b>${nf.format(v)} ₽</b><i style="width:${v/m*100}%"></i></div>`).join('')}`};
for(const i of['c-p','c-h','c-r'])$('#'+i).addEventListener('input',small);
for(const i of['m-w','m-u','m-h','m-c'])$('#'+i).addEventListener('input',med);
for(const i of['c-r','m-w','m-u','m-c'])$('#'+i).addEventListener('change',e=>{e.target.value=nf.format(num(i))});
small();med();

/* Неделя команды: закрашенный прямоугольник это люди × часы. Его тянут за угол, сумма считается от него */
{
  const box=$('#week'),area=$('.cells',box),cv=$('canvas',area),grab=$('.grab',area),g=cv.getContext('2d'),P=$('#c-p'),H=$('#c-h');
  let W=0,HH=0,R=8,p=0,h=0,raf=0,drag=false,shown=calm;
  const rows=n=>n<=8?8:n<=20?20:n<=50?50:99,DAY=8,gapD=()=>W<600?6:12;
  const xOf=q=>{const d=(W-gapD()*4)/5,k=Math.min(4,Math.floor(Math.max(0,q-.001)/DAY));return k*(d+gapD())+(q-k*DAY)/DAY*d};
  const hOf=x=>{const d=(W-gapD()*4)/5,k=Math.max(0,Math.min(4,Math.floor(x/(d+gapD()))));return k*DAY+Math.min(1,Math.max(0,(x-k*(d+gapD()))/d))*DAY};
  const draw=()=>{const rh=HH/R,c=(W-gapD()*4)/40,s=W<600?1:rh>14?3:1;g.clearRect(0,0,W,HH);
    for(let r=0;r<R;r++)for(let k=0;k<40;k++){const x=Math.floor(k/8)*(c*8+gapD())+(k%8)*c,y=r*rh,f=Math.max(0,Math.min(1,h-k))*Math.max(0,Math.min(1,p-r));
      g.fillStyle='#d3d6d1';g.fillRect(x,y,c-s,rh-s);if(f>0){g.fillStyle='#ef4a1d';g.fillRect(x,y,(c-s)*Math.max(0,Math.min(1,h-k)),(rh-s)*Math.max(0,Math.min(1,p-r)))}}
    const gx=xOf(h),gy=p*rh;grab.style.transform=`translate(${gx}px,${gy}px)`;grab.firstChild.style.cssText=gx>W-150?'left:auto;right:46px':''};
  const step=()=>{raf=0;const tp=shown?num('c-p'):0,th=shown?Math.min(40,num('c-h')):0,e=calm||drag?1:.2;p+=(tp-p)*e;h+=(th-h)*e;if(Math.abs(tp-p)+Math.abs(th-h)<.01){p=tp;h=th}draw();if(p!==tp||h!==th)go()},go=()=>{if(!raf)raf=requestAnimationFrame(step)};
  const set=(e,v)=>{const s=String(v).replace('.',e.type==='text'?',':'.');if(e.value!==s){e.value=s;e.dispatchEvent(new Event('input',{bubbles:true}))}};
  const paint=e=>{const b=area.getBoundingClientRect();box.classList.add('used');set(P,Math.max(1,Math.min(R,Math.ceil((e.clientY-b.top)/HH*R-.15))));set(H,Math.max(1,Math.min(40,Math.round(hOf(e.clientX-b.left)+.2))))};
  area.addEventListener('pointerdown',e=>{if(e.button||(e.pointerType!=='mouse'&&!e.target.closest('.grab')))return;e.preventDefault();drag=true;box.classList.add('drag');area.setPointerCapture(e.pointerId);if(!e.target.closest('.grab'))paint(e)});
  area.addEventListener('pointermove',e=>drag&&paint(e));
  for(const t of['pointerup','pointercancel','lostpointercapture'])area.addEventListener(t,()=>{drag=false;box.classList.remove('drag')});
  area.addEventListener('click',e=>{if(e.pointerType!=='mouse'&&!e.target.closest('.grab'))paint(e)});
  const LIM={'c-p':[1,99],'c-h':[1,40],'c-r':[50,99950]},btns=$$('.st3 button');
  const word=(n,a,b,c)=>n%1?b:n%10===1&&n%100!==11?a:n%10>1&&n%10<5&&(n%100<10||n%100>20)?b:c;
  const sync=()=>{if(!drag)R=rows(num('c-p'));const q=num('c-p'),t=num('c-h');$('#l-p').textContent=word(q,'сотрудник','сотрудника','сотрудников');$('#l-h').textContent=word(t,'час','часа','часов')+' в\u00a0неделю у\u00a0каждого';
    for(const i of['c-p','c-h','c-r']){const e=$('#'+i);e.style.setProperty('--c',Math.max(1,e.value.length))}
    btns.forEach(b=>{const v=num(b.dataset.for),[a,z]=LIM[b.dataset.for];b.disabled=+b.dataset.by<0?v<=a:v>=z});go()};
  btns.forEach(b=>b.onclick=()=>{const e=$('#'+b.dataset.for),[a,z]=LIM[b.dataset.for],v=Math.max(a,Math.min(z,num(e.id)+ +b.dataset.by));box.classList.add('used');set(e,e.id==='c-r'?nf.format(v):v)});
  for(const i of['c-p','c-h'])$('#'+i).addEventListener('change',e=>set(e.target,Math.max(LIM[i][0],Math.min(LIM[i][1],num(i)))));
  for(const i of['c-p','c-h','c-r'])$('#'+i).addEventListener('input',sync);$('#c-r').addEventListener('change',sync);
  new ResizeObserver(()=>{const q=Math.min(2,devicePixelRatio||1);W=area.clientWidth;HH=area.clientHeight;if(!W)return;$('.days',box).style.gap=gapD()+'px';cv.width=W*q;cv.height=HH*q;g.setTransform(q,0,0,q,0,0);draw();go()}).observe(area);
  new IntersectionObserver((e,o)=>{if(e.some(x=>x.isIntersecting)){shown=true;o.disconnect();go()}},{threshold:.4}).observe(area);
  sync();
}

/* Запись на звонок. CALL: адрес страницы записи (Google Календарь с Meet или другой сервис), она откроется в новом окне.
   Пока адрес пуст, кнопка внизу открывает готовое сообщение в Телеграме, остальные ведут к ней. */
{
  const CALL='',call=$('#call');
  const ask=like=>'https://t.me/Dburlaku?text='+encodeURIComponent('Здравствуйте! Хочу запланировать звонок.'+(like?' '+like[0].toUpperCase()+like.slice(1)+'.':''));
  call.href=CALL||ask();
  $$('[data-call]').forEach(a=>{if(CALL){a.href=CALL;a.target='_blank';a.rel='noopener'}else a.addEventListener('click',()=>call.href=ask(a.dataset.like))});

  /* Подвал: сутки из 24 полос, горит текущий час */
  const bars=$('#day');bars.innerHTML='<i></i>'.repeat(24);
  const tick=()=>{const t=new Date().toLocaleTimeString('ru-RU',{timeZone:'Europe/Moscow',hour:'2-digit',minute:'2-digit'});[...bars.children].forEach((b,i)=>b.classList.toggle('on',i===+t.slice(0,2)));$('#now').innerHTML=`Сейчас <b>${t}</b> в&nbsp;Москве. Программы работают круглые сутки`};
  tick();setInterval(tick,2e4);$('#year').textContent=`© ${new Date().getFullYear()} Третья смена`;
}

/* Страницы: у каждой свой заголовок вкладки, «Назад» возвращает на прежнее место */
const views=$$('.view'),title=document.title,places={};let now=location.hash,byLink=false;
document.addEventListener('click',e=>{if(e.target.closest('a[href^="#"]')){places[now]=scrollY;byLink=true}});
const route=e=>{const id=location.hash.slice(1)||'home',el=document.getElementById(id),back=e&&!byLink;byLink=false;now=location.hash;if(!el)return;
  const v=el.closest('.view'),turned=v?.hidden;if(v)views.forEach(x=>x.hidden=x!==v);
  const open=views.find(x=>!x.hidden),h=$('h1',open),inCase=open.id!=='home';
  document.title=inCase?h.textContent.replace(/\u00a0/g,' ')+' · '+title:title;
  inCase?$('nav a').setAttribute('aria-current','true'):$('nav a').removeAttribute('aria-current');
  if(e&&turned&&el===v){h.tabIndex=-1;h.focus({preventScroll:true})}
  if(back&&places[now]!=null)scrollTo(0,places[now]);else if(el===v)scrollTo(0,0);else el.scrollIntoView()};
addEventListener('hashchange',route);route();
}

/* Листы «Как мы работаем»: содержимое проявляется, когда лист выехал */
if(!matchMedia('(prefers-reduced-motion:reduce)').matches){const l=document.querySelector('.sheets'),o=new IntersectionObserver(e=>e.forEach(x=>{if(x.isIntersecting){x.target.classList.add('in');o.unobserve(x.target)}}),{threshold:.35});l.classList.add('anim');[...l.children].forEach(x=>o.observe(x))}
