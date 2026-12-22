{
const $=(s,r=document)=>r.querySelector(s),$$=(s,r=document)=>[...r.querySelectorAll(s)];
const calm=matchMedia('(prefers-reduced-motion:reduce)').matches,N=36,pad=n=>String(n).padStart(2,'0');
const nf=new Intl.NumberFormat('ru-RU',{maximumFractionDigits:0});

/* Кадры 3D-сцены: первый сразу, остальные следом; пока кадр не загружен, показываем ближайший готовый */
const film=(name,cv)=>{
  const im=[],g=cv.getContext('2d');let last=-1,want=0;
  const draw=f=>{want=f;let k=f;while(k>0&&!im[k]?.ok)k--;if(!im[k]?.ok||k===last)return;last=k;g.clearRect(0,0,cv.width,cv.height);g.drawImage(im[k],0,0,cv.width,cv.height)};
  const load=i=>new Promise(r=>{const a=im[i]=new Image();a.onload=()=>{a.ok=1;draw(want);r()};a.onerror=r;a.src=`img/${name}/${pad(i)}.webp`});
  let all;return{draw,first:()=>im[0]||load(0),rest:()=>all||=(async()=>{const q=[...Array(N-1)].map((_,i)=>i+1);await Promise.all([1,2,3,4].map(async()=>{while(q.length)await load(q.shift())}))})()};
};

/* Первый экран: прокрутка или ползунок ведёт стол через целые сутки */
{
  const s=$('#top'),cv=$('canvas',s),r=$('#scrub'),clock=$('#clock'),say=$('#say'),f=film('day',cv);
  const lines=[[0,'День начался, почта и\u00a0чаты уже полны'],[.1,'Заказы попадают в\u00a0учёт, как только приходят'],[.38,'Люди ушли домой, работа продолжается'],[.6,'Пришёл новый заказ, план пересчитан'],[.86,'Всё на\u00a0местах, можно брать новое']];
  const show=k=>{const t=k/(N-1),m=Math.round(t*144)*10+540,h=Math.floor(m/60)%24;f.draw(k);r.value=k;
    clock.textContent=r.ariaValueText=pad(h)+':'+pad(m%60);const l=lines.findLast(x=>t>=x[0])[1];if(say.textContent!==l)say.textContent=l};
  if(!calm)s.classList.add('live');
  Promise.resolve(f.first()).then(f.rest);
  r.oninput=()=>show(+r.value);
  const wide=matchMedia('(min-width:1001px) and (min-height:620px)');let k0=0;
  const pin=()=>{if(calm||s.closest('[hidden]'))return;const b=s.getBoundingClientRect(),H=innerHeight,c=cv.getBoundingClientRect();if(b.bottom<0)return;
    const p=wide.matches?-(b.top-64)/(b.height-H+64)*1.15-.03:(H*.5-c.top)/(H*.45);
    const k=Math.round(Math.max(0,Math.min(1,p))*(N-1));if(k!==k0){k0=k;show(k)}};
  show(0);addEventListener('scroll',pin,{passive:true});
}

/* Калькуляторы */
const num=id=>Math.max(0,parseFloat($('#'+id).value.replace(/\s/g,'').replace(',','.'))||0);
const small=()=>{const h=num('c-p')*num('c-h')*52/12;$('#c-out').innerHTML=`В месяц уходит<strong>${nf.format(h*num('c-r'))} ₽</strong>Это ${nf.format(h)} ч в месяц и ${nf.format(h*12*num('c-r'))} ₽ в год. Автоматизация вернёт часть этих часов, какую именно, скажем после разговора.`};
const med=()=>{const a=[['Списания',num('m-w')],['Срочные закупки',num('m-u')],['Простои',num('m-h')*num('m-c')]],s=a.reduce((x,y)=>x+y[1],0),m=Math.max(...a.map(x=>x[1]),1);
  $('#m-out').innerHTML=`Теряете в месяц<strong>${nf.format(s)} ₽</strong>${a.map(([n,v])=>`<div class="bar${v===m?' top':''}"><span>${n}</span><b>${nf.format(v)} ₽</b><i style="width:${v/m*100}%"></i></div>`).join('')}`};
for(const i of['c-p','c-h','c-r'])$('#'+i).addEventListener('input',small);
for(const i of['m-w','m-u','m-h','m-c'])$('#'+i).addEventListener('input',med);
for(const i of['c-r','m-w','m-u','m-c'])$('#'+i).addEventListener('change',e=>{e.target.value=nf.format(num(i))});
small();med();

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
