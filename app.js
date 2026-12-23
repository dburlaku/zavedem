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
const med=()=>{const v=num('m-w')+num('m-u')+num('m-h')*num('m-c');$('#m-out').innerHTML=`<strong>${nf.format(v)}\u00a0₽</strong>теряете в\u00a0месяц.<br>За\u00a0год ${nf.format(v*12)}\u00a0₽`};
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
  const LIM={'c-p':[1,99],'c-h':[1,40],'c-r':[50,99950]},btns=$$('#week ~ .set button');
  const word=(n,a,b,c)=>n%1?b:n%10===1&&n%100!==11?a:n%10>1&&n%10<5&&(n%100<10||n%100>20)?b:c;
  const sync=()=>{if(!drag)R=rows(num('c-p'));const q=num('c-p'),t=num('c-h');$('#l-p').textContent=word(q,'рабочее место','рабочих места','рабочих мест');$('#l-h').textContent=word(t,'час','часа','часов')+' в\u00a0неделю на\u00a0каждом';
    for(const i of['c-p','c-h','c-r']){const e=$('#'+i);e.style.setProperty('--c',Math.max(1,e.value.length))}
    btns.forEach(b=>{const v=num(b.dataset.for),[a,z]=LIM[b.dataset.for];b.disabled=+b.dataset.by<0?v<=a:v>=z});go()};
  btns.forEach(b=>b.onclick=()=>{const e=$('#'+b.dataset.for),[a,z]=LIM[b.dataset.for],v=Math.max(a,Math.min(z,num(e.id)+ +b.dataset.by));box.classList.add('used');set(e,e.id==='c-r'?nf.format(v):v)});
  for(const i of['c-p','c-h'])$('#'+i).addEventListener('change',e=>set(e.target,Math.max(LIM[i][0],Math.min(LIM[i][1],num(i)))));
  for(const i of['c-p','c-h','c-r'])$('#'+i).addEventListener('input',sync);$('#c-r').addEventListener('change',sync);
  new ResizeObserver(()=>{const q=Math.min(2,devicePixelRatio||1);W=area.clientWidth;HH=area.clientHeight;if(!W)return;$('.days',box).style.gap=gapD()+'px';cv.width=W*q;cv.height=HH*q;g.setTransform(q,0,0,q,0,0);draw();go()}).observe(area);
  new IntersectionObserver((e,o)=>{if(e.some(x=>x.isIntersecting)){shown=true;o.disconnect();go()}},{threshold:.4}).observe(area);
  sync();
}

/* Потери за месяц: длина каждой полосы это рубли, масштаб общий. Полосу тянут за край */
{
  const box=$('#loss'),C=40,ids=['m-w','m-u','m-h','m-c'],LIM={'m-w':[0,99999999],'m-u':[0,99999999],'m-h':[0,720],'m-c':[1000,9999999]};
  const rub=i=>i==='m-h'?num('m-h')*num('m-c'):num(i);
  let U=25000,active=null,shown=calm,raf=0;
  const R=$$('.row',box).map(e=>({e,id:e.dataset.row,a:$('.cells',e),g:$('canvas',e).getContext('2d'),k:$('.grab',e),v:0}));
  const unit=()=>{const m=Math.max(...R.map(r=>rub(r.id)));let u=25000,i=0;while(m>u*C)u*=[2,2.5,2][i++%3];return u};
  const draw=r=>{const {g,W,H}=r;if(!W)return;const c=W/C,s=W<600?1:3,n=r.v/U;g.clearRect(0,0,W,H);for(let k=0;k<C;k++){g.fillStyle='#d3d6d1';g.fillRect(k*c,0,c-s,H);const f=Math.max(0,Math.min(1,n-k));if(f){g.fillStyle='#ef4a1d';g.fillRect(k*c,0,(c-s)*f,H)}}
    const x=Math.min(W,n*c);r.k.style.transform=`translate(${x}px,${H/2}px)`;const b=$('b',r.k);if(b)b.style.cssText=x>W-150?'left:auto;right:46px':''};
  const step=()=>{raf=0;let more=false;for(const r of R){const t=shown?rub(r.id):0,e=calm||active===r?1:.2;r.v+=(t-r.v)*e;if(Math.abs(t-r.v)<U*.01)r.v=t;else more=true;draw(r)}if(more)go()},go=()=>{if(!raf)raf=requestAnimationFrame(step)};
  const set=(i,v)=>{const e=$('#'+i),[a,z]=LIM[i];v=Math.max(a,Math.min(z,v));e.value=e.type==='text'?nf.format(v):v;e.dispatchEvent(new Event('input',{bubbles:true}))};
  const paint=(r,x)=>{box.classList.add('used');const b=r.a.getBoundingClientRect(),v=Math.max(0,Math.min(1,(x-b.left)/b.width))*C*U;r.id==='m-h'?set('m-h',Math.round(v/Math.max(1,num('m-c')))):set(r.id,Math.round(v/(U/5))*(U/5))};
  for(const r of R){
    r.a.addEventListener('pointerdown',e=>{if(e.button||(e.pointerType!=='mouse'&&!e.target.closest('.grab')))return;if(e.pointerType==='mouse')e.preventDefault();active=r;r.a.classList.add('drag');r.a.setPointerCapture(e.pointerId);if(!e.target.closest('.grab'))paint(r,e.clientX)});
    r.a.addEventListener('pointermove',e=>active===r&&paint(r,e.clientX));
    for(const t of['pointerup','pointercancel','lostpointercapture'])r.a.addEventListener(t,()=>{if(active===r){active=null;r.a.classList.remove('drag');sync()}});
    r.a.addEventListener('click',e=>{if(e.pointerType!=='mouse'&&!e.target.closest('.grab'))paint(r,e.clientX)});
    new ResizeObserver(()=>{const q=Math.min(2,devicePixelRatio||1),c=r.g.canvas;r.W=r.a.clientWidth;r.H=r.a.clientHeight;if(!r.W)return;c.width=r.W*q;c.height=r.H*q;r.g.setTransform(q,0,0,q,0,0);draw(r);go()}).observe(r.a)}
  const btns=$$('.st3 button',box);
  const sync=()=>{if(!active)U=unit();$('#l-unit').textContent=`Клетка это ${nf.format(U)}\u00a0₽`;const h=num('m-h');$('#l-hh').textContent=h%1?'часа':h%10===1&&h%100!==11?'час':h%10>1&&h%10<5&&(h%100<10||h%100>20)?'часа':'часов';
    for(const i of ids){const e=$('#'+i);e.style.setProperty('--c',Math.max(1,e.value.length))}
    btns.forEach(b=>{const v=num(b.dataset.for),[a,z]=LIM[b.dataset.for];b.disabled=+b.dataset.by<0?v<=a:v>=z});go()};
  btns.forEach(b=>b.onclick=()=>{box.classList.add('used');set(b.dataset.for,num(b.dataset.for)+ +b.dataset.by)});
  for(const i of ids){$('#'+i).addEventListener('input',sync);$('#'+i).addEventListener('change',sync)}
  new IntersectionObserver((e,o)=>{if(e.some(x=>x.isIntersecting)){shown=true;o.disconnect();go()}},{threshold:.3}).observe(box);
  sync();
}

/* Один источник: в первом режиме новую цифру видит только тот, кто принял заказ, во втором все сразу */
{
  const box=$('#source'),ol=$('.places',box),sp=n=>nf.format(n),pl=(n,a,b,c)=>n%10===1&&n%100!==11?a:n%10>1&&n%10<5&&(n%100<10||n%100>20)?b:c;
  const P=[['Продажи','Менеджер',q=>sp(q)+' шт','обещал клиенту'],['Производство','Плановик',q=>sp(q)+' шт','поставил в план'],['Производство','Мастер смены',q=>Math.ceil(q/400)+' '+pl(Math.ceil(q/400),'смена','смены','смен'),'занял линию'],['Склад','Кладовщик',q=>sp(q*.5)+' кг','готовит сырья'],['Маркетинг','Маркетолог',q=>sp(4000-q)+' шт','остаётся под акцию']];
  ol.innerHTML=P.map((p,i)=>`<li style="--i:${i}"><small>${p[0]}</small><b>${p[1]}</b><strong></strong><span>${p[3]}</span></li>`).join('');
  const li=[...ol.children];let q=1200,one=false,seen=P.map(()=>1200),moved=false,t=0;
  const show=()=>{$('#q').textContent=sp(q);if(one)seen=seen.map(()=>q);else seen[0]=q;
    let old=0;li.forEach((e,i)=>{const same=P[i][2](seen[i])===P[i][2](q);if(!same)old++;e.classList.toggle('old',!same);e.classList.toggle('new',moved&&seen[i]===q&&(one||i===0));$('strong',e).textContent=P[i][2](seen[i])});
    $('#say').textContent=!moved?'Пока заказ не меняли, цифры сходятся у\u00a0всех.':one?'Заказ поправили один раз, и\u00a0каждое рабочее место пересчитало свою часть.':old?`${old} ${pl(old,'рабочее место работает','рабочих места работают','рабочих мест работают')} по\u00a0старой цифре. Узнают из\u00a0звонка, из\u00a0чата или на\u00a0отгрузке.`:'Заказ вернули как был, цифры снова сошлись.';
    $$('[data-q]',box).forEach(b=>b.disabled=+b.dataset.q<0?q<=400:q>=3600)};
  $$('[data-q]',box).forEach(b=>b.onclick=()=>{clearTimeout(t);moved=true;q+=+b.dataset.q;show()});
  const M=$$('[data-m]',box);M.forEach(b=>b.onclick=()=>{clearTimeout(t);const was=one;one=b.dataset.m==='1';M.forEach(x=>x.ariaPressed=String(x===b));if(was&&!one)seen=P.map(()=>1200);if(!moved||q===1200){moved=true;if(q===1200)q=1500}show()});
  show();new IntersectionObserver((e,o)=>{if(e.some(x=>x.isIntersecting)){o.disconnect();if(!moved)t=setTimeout(()=>{moved=true;q=1500;show()},calm?0:900)}},{threshold:.6}).observe(ol);
}
/* Разбор рабочего места: четыре вопроса */
{
  const Q=['Что приходит','Что здесь решают','Что уходит дальше','Где обычно рвётся'],D={
    'Менеджер':['Заявка клиента, остатки, сроки','Что и\u00a0когда можно обещать','Заказ в\u00a0общий план','Срок обещают, не\u00a0видя загрузки линий'],
    'Плановик':['Заказы, остатки, мощность линий','Что и\u00a0на\u00a0какой линии выпускать','План смены и\u00a0потребность в\u00a0сырье','Заказ изменился, план пересчитывают вручную'],
    'Мастер смены':['План, сырьё, состав смены','Как расставить работу и\u00a0что делать при остановке','Факт выпуска и\u00a0причины простоя','О\u00a0простое узнают на\u00a0следующий день'],
    'Кладовщик':['Приход, заявка на\u00a0сырьё, задание на\u00a0отгрузку','Какую партию взять первой','Остатки по\u00a0партиям','В\u00a0программе одно, на\u00a0полке другое'],
    'Маркетолог':['Остатки, план выпуска, продажи','Что продвигать и\u00a0когда','Прогноз спроса','Акция уже идёт, а\u00a0товара под неё нет']};
  const p=$('.pick'),a=$('.ans'),K=Object.keys(D);p.innerHTML=K.map(k=>`<button type="button">${k}</button>`).join('');
  const go=n=>{[...p.children].forEach((b,i)=>b.ariaPressed=String(i===n));a.innerHTML=Q.map((q,i)=>`<div${i===3?' class="rip"':''}><dt>${q}</dt><dd>${D[K[n]][i]}</dd></div>`).join('')};
  [...p.children].forEach((b,i)=>b.onclick=()=>go(i));go(2);
}

/* Хозяин цифры */
{
  const D={'Заказ':['Система заказов','Менеджер','План, склад, отгрузка, отчёт руководителя'],'Остаток':['Складской учёт','Кладовщик','Продажи, план, закупки, сайт'],'План выпуска':['Система планирования','Плановик','Мастер смены, склад, продажи'],'Факт выпуска':['Экран на линии','Мастер смены','План, склад, расчёт оплаты'],'Часы':['Заявка или задача','Исполнитель','Акт клиенту, отчёт, бухгалтерия']},K=Object.keys(D),p=$('.pick2'),a=$('.ans2');
  p.innerHTML=K.map(k=>`<button type="button">${k}</button>`).join('');
  const go=n=>{[...p.children].forEach((b,i)=>b.ariaPressed=String(i===n));a.innerHTML=['Где она главная','Кто меняет','Кто только читает'].map((q,i)=>`<div${i?'':' class="hub"'}><dt>${q}</dt><dd>${D[K[n]][i]}</dd></div>`).join('')};
  [...p.children].forEach((b,i)=>b.onclick=()=>go(i));go(0);
}
/* Экран плана: заказ вырос, сырья не хватает, плановик выбирает вариант */
{
  const S=[
    {say:'Всё сходится: линии заняты, сырья хватает на каждый день.',st:'Расхождений нет',go:'Увеличить заказ 118',b:{a:[0,2],b:[2,2],c:[0,2],d:[2,1.5]},raw:0,log:[['09:15','План на неделю согласован']]},
    {say:'Заказ вырос, и план сразу пересчитался. Нехватка сырья видна в понедельник, хотя наступит она в среду.',st:'Не хватает сырья в среду',go:'Перенести заказ 122',b:{a:[0,3],b:[3,2],c:[0,2],d:[2,1.5]},raw:1,log:[['10:40','Клиент увеличил заказ 118, линия 1 занята на день дольше'],['10:40','В среду не хватает 120 кг. Можно перенести заказ 122 или докупить']]},
    {say:'Плановик выбрал перенос. Склад, мастер и продажи увидели новый план одновременно.',st:'Расхождений нет',go:'Показать сначала',b:{a:[0,3],b:[3,2],c:[0,2],d:[3.5,1.5]},raw:2,log:[['10:40','Клиент увеличил заказ 118'],['10:42','Плановик перенёс заказ 122. Причина: сырьё в среду']]}];
  let i=0;const box=$('#ps'),show=()=>{const s=S[i];$('#ps-say').textContent=s.say;$('#ps-st').textContent=s.st;$('#ps-go').textContent=s.go;
    $$('em',box).forEach(e=>{const [x,l]=s.b[e.dataset.k];e.style.setProperty('--x',x);e.style.setProperty('--l',l);e.className=e.dataset.k==='a'&&i?'h':/[cd]/.test(e.dataset.k)?'g':''});
    $$('.raw span',box).forEach((e,k)=>{const bad=s.raw===1&&k===2;e.className=bad?'bad':'';e.textContent=bad?'−120 кг':'хватает'});
    $('#ps-log').innerHTML=s.log.map(([t,x])=>`<li><time>${t}</time>${x}</li>`).join('')};
  $('#ps-go').onclick=()=>{i=(i+1)%3;show()};show();
}
/* Заявка: один и тот же статус у исполнителя, клиента и руководителя */
{
  const box=$('#ts'),el=$('#ts-in'),T=$$('.tabs button',box),C=['Новые','В работе','Готово'];let tab=0,s=0;
  const card=(n,t)=>`<div class="tk"><small>${n}</small>${t}</div>`,rest=[[card('Заявка 218','Доступ сотруднику')],[card('Заявка 211','Отчёт за месяц')],[card('Заявка 203','Обновить справочник')]];
  const V=[()=>`<div class="kan">${C.map((c,i)=>`<div><h3>${c}</h3>${i===s?`<div class="tk me"><small>Заявка 214</small>Не печатает касса${i===2?'<br>Записано 1,5 ч':''}<button type="button">${['Взять в работу','Закрыть, записать 1,5 ч','Вернуть в новые'][s]}</button></div>`:''}${rest[i].join('')}</div>`).join('')}</div>`,
    ()=>`<div class="cli"><h3>Заявка 214. Не печатает касса</h3><ol>${['Приняли в 09:20','Мастер занимается','Готово, проверьте'].map((x,i)=>`<li${i<=s?' class="on"':''}>${x}</li>`).join('')}</ol></div>`,
    ()=>{const a=12.5+(s===2?1.5:0),f=n=>String(n).replace('.',',');return `<table class="rep"><tr><th>Клиент</th><th>Заявок закрыто</th><th>Часов</th></tr><tr${s===2?' class="up"':''}><td>Магазин на углу</td><td>${s===2?9:8}</td><td>${f(a)}</td></tr><tr><td>Кафе у парка</td><td>5</td><td>7</td></tr><tr><td>Мастерская</td><td>11</td><td>18,5</td></tr><tr class="all"><td>За месяц</td><td>${s===2?25:24}</td><td>${f(a+25.5)}</td></tr></table>`}];
  const show=()=>{T.forEach((b,i)=>b.ariaPressed=String(i===tab));el.innerHTML=V[tab]();const b=$('.me button',el);if(b)b.onclick=()=>{s=(s+1)%3;show();$('.me button',el)?.focus({preventScroll:true})}};
  T.forEach((b,i)=>b.onclick=()=>{tab=i;show()});show();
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
  $$('header nav a').forEach((x,i)=>i===(open.id.startsWith('approach')?0:/^(blog|post)/.test(open.id)?2:inCase?1:-1)?x.setAttribute('aria-current','true'):x.removeAttribute('aria-current'));
  if(e&&turned&&el===v){h.tabIndex=-1;h.focus({preventScroll:true})}
  if(back&&places[now]!=null)scrollTo(0,places[now]);else if(el===v)scrollTo(0,0);else el.scrollIntoView()};
addEventListener('hashchange',route);route();
}

/* Листы «Как мы работаем»: содержимое проявляется, когда лист выехал */
if(!matchMedia('(prefers-reduced-motion:reduce)').matches){const l=document.querySelector('.sheets'),o=new IntersectionObserver(e=>e.forEach(x=>{if(x.isIntersecting){x.target.classList.add('in');o.unobserve(x.target)}}),{threshold:.35});l.classList.add('anim');[...l.children].forEach(x=>o.observe(x))}
