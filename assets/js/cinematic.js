
/* Pantheon VI — atmospheric effects, independent from game content and navigation. */
(()=>{
'use strict';
const body=document.body,doc=document.documentElement;
if(body.dataset.cinematicReady)return;body.dataset.cinematicReady='1';body.classList.add('cinematic');
const reduced=matchMedia('(prefers-reduced-motion: reduce)'),mobile=matchMedia('(max-width:850px)'),fine=matchMedia('(pointer:fine)');
const get=k=>{try{return localStorage.getItem(k)}catch{return null}},set=(k,v)=>{try{localStorage.setItem(k,v)}catch{}};
let enabled=get('pantheon-atmosphere')!=='off'&&!reduced.matches;
const stage=document.querySelector('.portal-stage'),landscape=document.querySelector('.portal-landscape');
const progress=document.createElement('div');progress.className='chronicle-progress';progress.setAttribute('aria-hidden','true');body.append(progress);
const curtain=document.createElement('div');curtain.className='chronicle-curtain';curtain.setAttribute('aria-hidden','true');body.append(curtain);
const footer=document.querySelector('.footer');
const credits=document.createElement('div');credits.className='chronicle-credit';
const credit=document.createElement('a');credit.href='https://www.pexels.com/photo/fog-over-mountains-4147169/';credit.target='_blank';credit.rel='noopener noreferrer';credit.textContent='Пейзаж: Alex Radelich / Pexels';
const toggle=document.createElement('button');toggle.type='button';credits.append(credit,toggle);footer?.append(credits);
function sync(){body.classList.toggle('fx-off',!enabled);toggle.textContent='Атмосфера: '+(enabled?'вкл.':'выкл.');toggle.setAttribute('aria-pressed',String(enabled));if(!enabled){body.style.setProperty('--pan-x','0px');body.style.setProperty('--pan-y','0px');body.style.setProperty('--parallax','0px')}else updateScroll()}
toggle.addEventListener('click',()=>{enabled=!enabled&&!reduced.matches;set('pantheon-atmosphere',enabled?'on':'off');sync();if(enabled)start()});
reduced.addEventListener?.('change',()=>{enabled=!reduced.matches&&get('pantheon-atmosphere')!=='off';sync();if(enabled)start()});
let scrollFrame=0;
function updateScroll(){const max=doc.scrollHeight-innerHeight;progress.style.transform='scaleX('+Math.max(0,Math.min(1,max?scrollY/max:0))+')';if(enabled&&stage){const r=stage.getBoundingClientRect();body.style.setProperty('--parallax',Math.min(65,Math.max(0,-r.top*.13))+'px')}}
addEventListener('scroll',()=>{if(!scrollFrame)scrollFrame=requestAnimationFrame(()=>{scrollFrame=0;updateScroll()})},{passive:true});
addEventListener('resize',updateScroll,{passive:true});updateScroll();sync();
let canvas,ctx,w=0,h=0,particles=[],raf=0,visible=true,last=0;
if(stage){
 const fx=document.createElement('div');fx.className='cinematic-fx';fx.setAttribute('aria-hidden','true');
 const ns='http://www.w3.org/2000/svg';
 const sigil=document.createElement('div');sigil.className='fx-sigil';
 const svg=document.createElementNS(ns,'svg');svg.setAttribute('viewBox','0 0 400 400');svg.setAttribute('fill','none');svg.setAttribute('stroke','currentColor');svg.setAttribute('stroke-width','.85');
 for(const r of [126,140,166,177]){const c=document.createElementNS(ns,'circle');c.setAttribute('cx','200');c.setAttribute('cy','200');c.setAttribute('r',r);svg.append(c)}
 for(let i=0;i<24;i++){const a=i*Math.PI/12,l=document.createElementNS(ns,'line');for(const [k,v] of Object.entries({x1:200+Math.cos(a)*166,y1:200+Math.sin(a)*166,x2:200+Math.cos(a)*(i%3?172:185),y2:200+Math.sin(a)*(i%3?172:185)}))l.setAttribute(k,v);svg.append(l)}
 const star=document.createElementNS(ns,'path');star.setAttribute('d','M200 45 231 169 355 200 231 231 200 355 169 231 45 200 169 169Z M200 82 318 200 200 318 82 200Z');svg.append(star);sigil.append(svg);fx.append(sigil);
 for(const cls of ['fx-rays','fx-mist','fx-mist second']){const d=document.createElement('div');d.className=cls;fx.append(d)}
 canvas=document.createElement('canvas');canvas.className='fx-particles';fx.append(canvas);stage.append(fx);ctx=canvas.getContext('2d',{alpha:true});
 function resize(){if(!ctx)return;const r=stage.getBoundingClientRect();w=Math.round(r.width);h=Math.round(r.height);const dpr=Math.min(devicePixelRatio||1,mobile.matches?1.25:1.5);canvas.width=Math.max(1,Math.round(w*dpr));canvas.height=Math.max(1,Math.round(h*dpr));ctx.setTransform(dpr,0,0,dpr,0,0);particles=Array.from({length:mobile.matches?28:76},()=>spawn(true))}
 function spawn(initial=false){const ash=Math.random()<.3,x=Math.random()*w;return {x,y:initial?Math.random()*h:h+Math.random()*45,r:ash?.5+Math.random()*1.2:.7+Math.random()*1.5,v:ash?12+Math.random()*13:22+Math.random()*35,drift:(Math.random()-.5)*12,phase:Math.random()*6.28,alpha:.25+Math.random()*.65,ash,warm:x>w*.56}}
 resize();if('ResizeObserver'in window)new ResizeObserver(resize).observe(stage);else addEventListener('resize',resize,{passive:true});
 if('IntersectionObserver'in window)new IntersectionObserver(es=>{visible=es[0].isIntersecting;fx.classList.toggle('fx-idle',!visible);if(visible)start()},{rootMargin:'80px'}).observe(stage);
 stage.addEventListener('pointermove',e=>{if(!enabled||!fine.matches||mobile.matches)return;const r=stage.getBoundingClientRect();body.style.setProperty('--pan-x',((e.clientX-r.left)/r.width-.5)*-19+'px');body.style.setProperty('--pan-y',((e.clientY-r.top)/r.height-.5)*-13+'px')},{passive:true});
 stage.addEventListener('pointerleave',()=>{body.style.setProperty('--pan-x','0px');body.style.setProperty('--pan-y','0px')},{passive:true});
}
function frame(t){raf=0;if(!enabled||!visible||document.hidden||!ctx)return;const interval=mobile.matches?33:20;if(t-last>=interval){const dt=Math.min(.065,(t-last)/1000||.033);last=t;ctx.clearRect(0,0,w,h);for(const p of particles){p.y-=p.v*dt;p.x+=(p.drift+Math.sin(t*.001+p.phase)*8)*dt;if(p.y< -10||p.x< -30||p.x>w+30){Object.assign(p,spawn(false));continue}const a=p.alpha*(.72+.28*Math.sin(t*.003+p.phase));ctx.globalAlpha=a;ctx.fillStyle=p.ash?'#c5c0b7':p.warm?'#ffad72':'#ffe8a9';ctx.beginPath();ctx.arc(p.x,p.y,p.r,0,Math.PI*2);ctx.fill();if(!p.ash){ctx.globalAlpha=a*.16;ctx.beginPath();ctx.arc(p.x,p.y,p.r*3.4,0,Math.PI*2);ctx.fill()}}ctx.globalAlpha=1}raf=requestAnimationFrame(frame)}
function start(){if(ctx&&enabled&&visible&&!document.hidden&&!raf){last=performance.now();raf=requestAnimationFrame(frame)}}
document.addEventListener('visibilitychange',()=>{stage?.querySelector('.cinematic-fx')?.classList.toggle('fx-idle',document.hidden||!visible);if(document.hidden){if(raf)cancelAnimationFrame(raf);raf=0}else start()});start();
if('IntersectionObserver'in window&&!reduced.matches){const io=new IntersectionObserver(es=>{for(const e of es)if(e.isIntersecting){if(enabled)e.target.classList.add('chronicle-reveal');io.unobserve(e.target)}},{threshold:.10});document.querySelectorAll('.story-chapter,.atlas-section').forEach(e=>io.observe(e))}
const prefetched=new Set();
function localLink(a){if(!a||a.target&&a.target!=='_self'||a.hasAttribute('download'))return null;const u=new URL(a.href,location.href);if(u.origin!==location.origin||!/^https?:$/.test(u.protocol)||!u.pathname.startsWith(new URL(body.dataset.root||'./',location.href).pathname)||u.pathname===location.pathname)return null;return /(?:\.html|\/)$/i.test(u.pathname)?u:null}
function prefetch(e){if(navigator.connection?.saveData||/2g/.test(navigator.connection?.effectiveType||''))return;const u=localLink(e.target.closest('a[href]'));if(!u||prefetched.has(u.pathname)||prefetched.size>=6)return;prefetched.add(u.pathname);const l=document.createElement('link');l.rel='prefetch';l.href=u.href;document.head.append(l)}
document.addEventListener('pointerover',prefetch,{passive:true});document.addEventListener('focusin',prefetch);
let leaving=false;
document.addEventListener('click',e=>{if(!enabled||reduced.matches||e.defaultPrevented||e.button!==0||e.metaKey||e.ctrlKey||e.shiftKey||e.altKey)return;const u=localLink(e.target.closest('a[href]'));if(!u||leaving)return;
// Native cross-document transitions where supported; the fade below is only the fallback.
if('onpagereveal'in window&&CSS.supports('view-transition-name: none'))return;
e.preventDefault();leaving=true;document.querySelector('dialog[open]')?.close();body.classList.add('chronicle-leaving');setTimeout(()=>location.assign(u.href),150)
});
addEventListener('pageshow',()=>{leaving=false;body.classList.remove('chronicle-leaving');updateScroll();start()});
})();
