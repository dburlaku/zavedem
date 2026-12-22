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

/* Первый экран: прокрутка или ползунок раскладывает документы по участкам */
{
  const s=$('#top'),cv=$('canvas',s),r=$('#scrub'),f=film('flow',cv);
  if(!calm)s.classList.add('live');
  f.first().then?.(f.rest)??f.rest();
  r.oninput=()=>f.draw(+r.value);
  const wide=matchMedia('(min-width:1001px) and (min-height:620px)');let k0=-1;
  const pin=()=>{if(calm||s.closest('[hidden]'))return;const b=s.getBoundingClientRect(),H=innerHeight,c=cv.getBoundingClientRect();if(b.bottom<0)return;
    const p=wide.matches?-(b.top-64)/(b.height-H+64)*1.2-.04:(H*.62-c.top)/(H*.55);
    const k=Math.round(Math.max(0,Math.min(1,p))*(N-1));if(k!==k0){k0=k;r.value=k;f.draw(k)}};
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
