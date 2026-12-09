/* Pantheon Chronicles — local, curated RU / EN / UK dictionaries. */
(()=>{
'use strict';
const langs=['ru','en','uk'],labels={ru:'RU',en:'EN',uk:'UA'},names={ru:'Русский',en:'English',uk:'Українська'};
const url=new URL(location.href),param=url.searchParams.get('lang'),stored=(()=>{try{return localStorage.getItem('pantheon-language')}catch{return null}})();
const lang=langs.includes(param)?param:langs.includes(stored)?stored:'ru';
try{localStorage.setItem('pantheon-language',lang)}catch{}
document.documentElement.lang=lang;
const ui={ru:{language:'Язык сайта',results:n=>'Совпадений: '+n+'. Показано до 40.',heroes:(n,m)=>'Показано '+n+' из '+m},en:{language:'Website language',results:n=>'Matches: '+n+'. Showing up to 40.',heroes:(n,m)=>'Showing '+n+' of '+m},uk:{language:'Мова сайту',results:n=>'Збігів: '+n+'. Показано до 40.',heroes:(n,m)=>'Показано '+n+' з '+m}}[lang];
const select=document.createElement('select');select.className='language-switch';select.setAttribute('aria-label',ui.language);select.title=ui.language;
for(const l of langs){const opt=document.createElement('option');opt.value=l;opt.textContent=labels[l];opt.label=labels[l]+' · '+names[l];select.append(opt)}
select.value=lang;document.getElementById('theme')?.before(select);
select.addEventListener('change',()=>{try{localStorage.setItem('pantheon-language',select.value);sessionStorage.setItem('pantheon-language-scroll',String(scrollY))}catch{}const u=new URL(location.href);u.searchParams.set('lang',select.value);location.replace(u.href)});
const restore=()=>{try{const y=sessionStorage.getItem('pantheon-language-scroll');if(y!==null){sessionStorage.removeItem('pantheon-language-scroll');if(!location.hash)requestAnimationFrame(()=>scrollTo({top:Number(y)||0,behavior:'instant'}))}}catch{}};
if(lang==='ru'){restore();return}
const dict=Object.assign({},window.PANTHEON_TRANSLATIONS_COMMON?.[lang],window.PANTHEON_TRANSLATIONS_A?.[lang],window.PANTHEON_TRANSLATIONS_B?.[lang]);
if(Object.keys(dict).length<500){console.warn('Pantheon: localization dictionaries unavailable; original text retained');document.documentElement.lang='ru';return}
const own=k=>Object.prototype.hasOwnProperty.call(dict,k);
const clean=s=>String(s).replace(/&#x27;|&#39;|&apos;/g,"'").replace(/&amp;/g,'&').replace(/&quot;/g,'"').replace(/&lt;/g,'<').replace(/&gt;/g,'>');
function t(raw){
 const s=clean(raw).trim();if(!s)return raw;
 if(own(s))return dict[s];
 let m=s.match(/^Пассивная особенность: (.*?)\. Герой развивается в ходе Испытания Воли; на 15-м уровне открывается Форма Владыки\.$/);
 if(m)return lang==='en'?'Passive trait: '+t(m[1])+'. The hero grows stronger during the Trial of Will; Lord Form unlocks at level 15.':'Пасивна особливість: '+t(m[1])+'. Герой розвивається під час Випробування Волі; на 15-му рівні відкривається Форма Володаря.';
 if(m=s.match(/^Показано (\d+) из (\d+)$/))return ui.heroes(m[1],m[2]);
 if(m=s.match(/^Совпадений: (\d+)\. Показано до 40\.$/))return ui.results(m[1]);
 if(m=s.match(/^(\d+) героев$/))return m[1]+(lang==='en'?' heroes':' героїв');
 if(m=s.match(/^([\d,.]+) м\/с$/))return lang==='en'?m[1].replace(',','.')+' m/s':s;
 if(m=s.match(/^([\d,.]+) с$/))return lang==='en'?m[1].replace(',','.')+' s':s;
 if(m=s.match(/^Обелиск (\d+)$/))return dict['Обелиск']+' '+m[1];
 if(m=s.match(/^Ступень ([IV]+)$/))return dict['Ступень']+' '+m[1];
 if(m=s.match(/^(.*?)\s*([↗→])$/)){let v=t(m[1]);if(v!==m[1])return v+' '+m[2]}
 if(s.includes(' · '))return s.split(' · ').map(p=>t(p)).join(' · ');
 return s
}
const escape=s=>s.replace(/[.*+?^\${}()|[\]\\]/g,'\\$&');
const keys=Object.keys(dict).sort((a,b)=>b.length-a.length);
const pattern=new RegExp(keys.map(escape).join('|'),'g');
function translateLong(s){return clean(s).replace(/Пассивная особенность: .*?\. Герой развивается в ходе Испытания Воли; на 15-м уровне открывается Форма Владыки\./g,v=>t(v)).replace(pattern,v=>dict[v]).replace(/(\d+) (м\/с|с)(?=\s|$)/g,(m,n,u)=>lang==='en'?n+' '+(u==='с'?'s':'m/s'):m)}
// Keep original machine-readable option values; the existing filters continue to work.
document.querySelectorAll('#faction option,#role option').forEach(o=>{if(!o.hasAttribute('value'))o.value=o.textContent.trim()});
document.querySelectorAll('.hero-card[data-search]').forEach(c=>{const original=c.dataset.search;c.dataset.search=original+' '+translateLong(original)});
if(Array.isArray(window.PANTHEON_INDEX))window.PANTHEON_INDEX=window.PANTHEON_INDEX.map(x=>({...x,title:t(x.title),section:t(x.section),text:translateLong(x.text)}));
if(Array.isArray(window.PANTHEON_POINTS))window.PANTHEON_POINTS.forEach(p=>{p.name=t(p.name);p.info=t(p.info)});
const attrs=['aria-label','title','placeholder','alt'];
function textNode(n){const old=n.nodeValue;if(!old||!/[А-Яа-яЁё]/.test(old))return;const p=n.parentElement;if(!p||p.closest('script,style,textarea,.language-switch'))return;const s=old.trim();if(!s)return;const v=t(s);if(v!==s)n.nodeValue=old.replace(s,v)}
function attrNode(e){if(e.nodeType!==1||e.closest('.language-switch'))return;for(const a of attrs){const v=e.getAttribute(a);if(v){const z=t(v);if(z!==v)e.setAttribute(a,z)}}}
function walk(e){if(e.nodeType===3){textNode(e);return}if(e.nodeType!==1)return;attrNode(e);const tw=document.createTreeWalker(e,NodeFilter.SHOW_TEXT);let n;while(n=tw.nextNode())textNode(n);e.querySelectorAll('[aria-label],[title],[placeholder],[alt]').forEach(attrNode)}
walk(document.body);document.title=t(document.title);
const meta=document.querySelector('meta[name="description"]');if(meta)meta.content=t(meta.content);
const observer=new MutationObserver(records=>{for(const r of records){if(r.type==='characterData')textNode(r.target);else if(r.type==='attributes')attrNode(r.target);else for(const n of r.addedNodes)walk(n)}});
observer.observe(document.body,{subtree:true,childList:true,characterData:true,attributes:true,attributeFilter:attrs});
document.getElementById('global-query')?.dispatchEvent(new Event('input'));
restore();
})();