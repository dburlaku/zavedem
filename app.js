{
const $=(s,r=document)=>r.querySelector(s),$$=(s,r=document)=>[...r.querySelectorAll(s)];
const calm=matchMedia('(prefers-reduced-motion:reduce)').matches,N=24,pad=n=>String(n).padStart(2,'0');
const nf=new Intl.NumberFormat('ru-RU',{maximumFractionDigits:0});

/* Кадры 3D-сцены: первый сразу, остальные следом; пока кадр не загружен, показываем ближайший готовый */
const film=(name,cv)=>{
  const im=[],g=cv.getContext('2d');let last=-1,want=0;
  const draw=f=>{want=f;let k=f;while(k>0&&!im[k]?.ok)k--;if(!im[k]?.ok||k===last)return;last=k;g.clearRect(0,0,cv.width,cv.height);g.drawImage(im[k],0,0,cv.width,cv.height)};
  const load=i=>new Promise(r=>{const a=im[i]=new Image();a.onload=()=>{a.ok=1;draw(want);r()};a.onerror=r;a.src=`img/${name}/${pad(i)}.webp`});
  let all;return{draw,first:()=>im[0]||load(0),rest:()=>all||=(async()=>{const q=[...Array(N-1)].map((_,i)=>i+1);await Promise.all([1,2,3,4].map(async()=>{while(q.length)await load(q.shift())}))})()};
};

/* Заводная игрушка: ключ даёт завод, завод постепенно кончается */
const toys={};
for(const el of $$('.toy')){
  const cv=$('canvas',el),name=el.dataset.toy;cv.width=+el.dataset.w;cv.height=+el.dataset.h;
  const f=film(name,cv);let ph=0,en=0,run=0,t0=0,seen=false,drag=null;
  const tick=t=>{const dt=Math.min(.06,(t-t0)/1000);t0=t;ph=(ph+dt*Math.min(1,en/2.2)*.62)%1;en=Math.max(0,en-dt);f.draw(Math.floor(ph*N));if(en>.02&&seen)run=requestAnimationFrame(tick);else run=0};
  const go=()=>{if(!run&&en>0&&seen){t0=performance.now();run=requestAnimationFrame(tick)}};
  const wind=s=>{en=Math.min(14,en+s);f.rest();go()};
  $('.wind',el).onclick=()=>wind(6);
  cv.onpointerdown=e=>{drag=[e.clientX,e.clientY,0];cv.setPointerCapture(e.pointerId)};
  cv.onpointermove=e=>{if(!drag)return;const d=Math.hypot(e.clientX-drag[0],e.clientY-drag[1]);drag=[e.clientX,e.clientY,drag[2]+d];wind(d/60)};
  cv.onpointerup=()=>{if(drag&&drag[2]<6)wind(6);drag=null};cv.onpointercancel=()=>drag=null;
  new IntersectionObserver(([x])=>{seen=x.isIntersecting;if(!seen)return;f.first();if(!el.met){el.met=1;if(!calm)f.rest().then(()=>{en=7;go()})}go()}).observe(cv);
}

/* Беспорядок и порядок: прокрутка или ползунок */
{
  const s=$('#order'),cv=$('canvas',s),r=$('#scrub'),f=film('order',cv);
  if(!calm)s.classList.add('live');
  new IntersectionObserver(([x],o)=>{if(x.isIntersecting){o.disconnect();f.first();f.rest()}},{rootMargin:'600px'}).observe(s);
  r.oninput=()=>f.draw(+r.value);
  const pin=()=>{if(calm)return;const b=s.getBoundingClientRect(),sticky=getComputedStyle($('.pin',s)).position==='sticky',H=innerHeight;
    if(b.bottom<0||b.top>H)return;
    const p=sticky?(64-b.top)/(b.height-H+64)*1.25-.05:(H*.75-b.top)/(H*.7);
    const k=Math.round(Math.max(0,Math.min(1,p))*(N-1));if(k!==pin.k){pin.k=k;r.value=k;f.draw(k)}};
  addEventListener('scroll',pin,{passive:true});
}

/* Калькуляторы */
const num=id=>Math.max(0,parseFloat($('#'+id).value.replace(',','.'))||0);
const small=()=>{const h=num('c-p')*num('c-h')*52/12;$('#c-out').innerHTML=`В месяц уходит<strong>${nf.format(h*num('c-r'))} ₽</strong>Это ${nf.format(h)} ч в месяц и ${nf.format(h*12*num('c-r'))} ₽ в год. Автоматизация вернёт часть этих часов, какую именно, скажем после разговора.`};
const med=()=>{const a=[['Списания',num('m-w')],['Срочные закупки',num('m-u')],['Простои',num('m-h')*num('m-c')]],s=a.reduce((x,y)=>x+y[1],0),m=Math.max(...a.map(x=>x[1]),1);
  $('#m-out').innerHTML=`Теряете в месяц<strong>${nf.format(s)} ₽</strong>${a.map(([n,v])=>`<div class="bar${v===m?' top':''}"><span>${n}</span><b>${nf.format(v)} ₽</b><i style="width:${v/m*100}%"></i></div>`).join('')}`};
for(const i of['c-p','c-h','c-r'])$('#'+i).addEventListener('input',small);
for(const i of['m-w','m-u','m-h','m-c'])$('#'+i).addEventListener('input',med);
small();med();

/* Текст задачи уходит в Телеграм вместе со ссылкой */
const tg=()=>{const t=$('#task').value.trim();$('#tg').href='https://t.me/Dburlaku'+(t?'?text='+encodeURIComponent('Здравствуйте! Наша задача: '+t):'')};
$('#task').addEventListener('input',tg);tg();
$$('[data-like]').forEach(a=>a.onclick=()=>{const t=$('#task');if(!t.value.trim()||t.value===t.like){t.value=t.like=a.dataset.like;t.dispatchEvent(new Event('input',{bubbles:true}))}});

/* Страницы */
const views=$$('.view');
const route=()=>{const id=location.hash.slice(1)||'home',el=document.getElementById(id);if(!el)return;
  const v=el.closest('.view');if(v)views.forEach(x=>x.hidden=x!==v);
  $$('nav a').forEach(a=>a.getAttribute('href')==='#'+id&&el===v?a.setAttribute('aria-current','page'):a.removeAttribute('aria-current'));
  if(el===v)scrollTo(0,0);else el.scrollIntoView()};
addEventListener('hashchange',route);route();
}
