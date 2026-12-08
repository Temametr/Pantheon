#!/usr/bin/env python3
"""Build all static pages. Source is kept verbatim in numbered content fragments."""
from pathlib import Path
from string import Template
import re, json, hashlib, html, shutil
import mistune
from bs4 import BeautifulSoup, NavigableString
ROOT=Path(__file__).resolve().parents[1]
source=ROOT/'source/master-book.md'
raw=source.read_bytes(); text=raw.decode('utf-8'); lines=text.splitlines(keepends=True)
E=lambda v:html.escape(str(v),quote=True)
md=mistune.create_markdown(escape=True,plugins=['table','strikethrough','url'])
# Exact original boundaries: no paragraph or heading is discarded.
plan=[(1,'intro','Начало книги','Введение'),(8,'rules','Статус и приоритет правил','Введение')]
short={1:'Игровой канон',2:'Мир и перемещение',3:'Объективы и Влияние',4:'Герои и экономика',5:'ИИ Повелителей',6:'Туман, искусство, UI',7:'Реализация в Godot',8:'Производство и проверка',9:'Боевая симуляция',10:'Решатель Повелителей',11:'Директивы и справедливость',12:'NPC, лагеря и боты',13:'План мира',14:'Интерфейс и сценарии',15:'Сеть и архитектура',16:'Художественные бюджеты',17:'Локализация и звук',18:'QA и приёмка',19:'Выпуск',20:'Боевое исполнение',21:'Сценарии Повелителей',22:'Сетевой протокол',23:'Макеты и сценарии',24:'Расширенная приёмка'}
for i,l in enumerate(lines,1):
 m=re.match(r'^## (\d+)\. ',l)
 if m:
  n=int(m[1]); plan.append((i,f'ch-{n:02}',f'{n}. {short[n]}','Концепция' if n<=8 else ('Норматив реализации' if n<=19 else 'Контракты и приёмка')))
for prefix,slug,title,group in [('## Приложение A.','appendix-a','A · Боевой справочник','Герои и способности'),('### Карточки Ангелов','angels-intro','Ангелы · общие правила','Герои и способности'),('### Синергии Ангелов','angels-synergy','Синергии Ангелов','Герои и способности'),('## Герои Демонов','demons-intro','Демоны · общие правила','Герои и способности'),('### Синергии Демонов','demons-synergy','Синергии Демонов','Герои и способности'),('### Сравнение фракций','factions','Сравнение фракций','Герои и способности'),('## Анимационный справочник.','animations','Анимации приложения A','Герои и способности'),('## Приложение B.','appendix-b','B · Реплики','Контент'),('# Часть II.','part-ii','Часть II · Норматив','Норматив реализации'),('# Приложение C.','appendix-c','C · Общие правила','Герои и способности'),('# Часть III.','part-iii','Часть III · Контракты','Контракты и приёмка')]:
 matches=[i for i,l in enumerate(lines,1) if l.startswith(prefix)]; assert len(matches)==1,(prefix,matches);plan.append((matches[0],slug,title,group))
hero_names=[('taron','Тарон'),('kael','Каэль'),('lyris','Лирис'),('seraphina','Серафина'),('ilarion','Иларион'),('grokh','Грокх'),('varkhan','Вархан'),('nox','Нокс'),('morzara',"Мор'Зара"),('skreit','Скрейт'),('aurel','Аурел'),('elion','Элион'),('selena','Селена'),('miriel','Мириэль'),('oriel','Ориэль'),('dargan','Дарган'),('raxis','Раксис'),('velkor','Велкор'),('nimera','Нимера'),('haris','Харис')]
hero_starts=[]
for k,(slug,name) in enumerate(hero_names):
 pattern=r'^### [1-5]\. '+re.escape(name)+r'(?:[, ]|$)' if k<10 else r'^## '+re.escape(name)+r','
 matches=[i for i,l in enumerate(lines,1) if re.match(pattern,l)];assert len(matches)==1,(name,matches);hero_starts.append(matches[0])
roles=['Авангард','Дуэлянт','Каратель','Хранитель','Тактик-Роумер']; heroes=[]
for k,((slug,name),i) in enumerate(zip(hero_names,hero_starts)):
 faction='Ангелы' if k%10<5 else 'Демоны'; role=roles[k%5]; title=re.sub(r'^#+\s+(?:\d+\.\s*)?','',lines[i-1]).strip(); epithet=re.split(r' — | · ',title)[0]; heroes.append(dict(slug=slug,name=name,title=title,epithet=epithet,role=role,faction=faction,app='A' if k<10 else 'C'));plan.append((i,'hero-'+slug,epithet,faction))
plan.sort(); assert len(set(x[0] for x in plan))==len(plan)
entries=[]
for j,(start,slug,nav,group) in enumerate(plan):
 end=plan[j+1][0]-1 if j+1<len(plan) else len(lines)
 name=f'{j+1:02d}-{slug}.md'; body=''.join(lines[start-1:end]); (ROOT/'content'/name).write_bytes(body.encode()); entries.append(dict(slug=slug,nav=nav,group=group,start=start,end=end,file=name,body=body,url=f'pages/{slug}.html'))
assert b''.join((ROOT/'content'/e['file']).read_bytes() for e in entries)==raw
by={e['slug']:e for e in entries}; template=Template((ROOT/'templates/page.html').read_text())
nav_groups=[('Навигация',[('index.html','Обзор'),('heroes.html','Каталог героев · 20'),('world.html','Интерактивная карта'),('coverage.html','Проверка полноты')]),('Введение',[]),('Концепция',[]),('Герои и способности',[]),('Контент',[]),('Норматив реализации',[]),('Контракты и приёмка',[])]
def nav(root,active):
 out=[]
 def link(url,label):return f'<a href="{root}{E(url)}"'+(' class="active" aria-current="page"' if url==active else '')+f'>{E(label)}</a>'
 for group,extra in nav_groups:
  out.append(f'<section class="navgroup"><h2>{E(group)}</h2>');out.extend(link(*x) for x in extra);out.extend(link(e['url'],e['nav']) for e in entries if e['group']==group)
  if group=='Герои и способности':
   for faction in ['Ангелы','Демоны']:
    out.append(f'<details><summary>{faction} · 10</summary>');out.extend(link(e['url'],e['nav']) for e in entries if e['group']==faction);out.append('</details>')
  out.append('</section>')
 return ''.join(out)
def write(url,title,body):
 root='../' if '/' in url else '';(ROOT/url).write_text(template.substitute(title=E(title),root=root,nav=nav(root,url),body=body),encoding='utf-8')
def crumb(group,title,root='../'):
 return f'<div class="breadcrumb"><a href="{root}index.html">Обзор</a><span>/</span><span>{E(group)}</span><span>/</span><span>{E(title)}</span></div>'
idx=[]; headings={}; missing=set(); tables=0
for e in entries:
 soup=BeautifulSoup(md(e['body']),'html.parser'); hs=soup.find_all(re.compile('^h[1-6]$')); title=hs[0].get_text(' ',strip=True) if hs else e['nav'];e['title']=title
 for j,h in enumerate(hs):
  txt=h.get_text(' ',strip=True); m=re.match(r'^(\d+(?:\.\d+)*)\.',txt); ident='s-'+m[1].replace('.','-') if m else f'heading-{j+1}'
  if any(x.get('id')==ident for x in hs[:j]):ident+=f'-{j+1}'
  h['id']=ident
  if e['slug'].startswith('ch-') and m:headings[m[1]]=e['url']+'#'+ident
  if j==0:h.name='h1'
  elif h.name=='h1':h.name='h2'
 # Preserve all local references as labelled unavailable; exact href stays in original Markdown.
 for a in soup.find_all('a',href=True):
  url=a['href']
  if not re.match(r'^(https?://|mailto:|#)',url):
   missing.add(url);a.name='span';a.attrs={'class':'missing','title':f'Файл не приложен: {url}'};a.append(' ['+url+' · не приложен]')
 for j,t in enumerate(soup.find_all('table')):
  wrap=soup.new_tag('div',attrs={'class':'table-wrap','tabindex':'0','role':'region','aria-label':f'Таблица {j+1}'});t.wrap(wrap);tables+=1
 e['soup']=soup;e['hs']=hs
# Auto-link only explicit § references where destination exists; text unchanged.
for e in entries:
 soup=e['soup']; hs=e['hs'];
 for node in list(soup.find_all(string=True)):
  if not isinstance(node,NavigableString) or node.parent.name in ['a','code','pre','span','script'] or node.find_parent(['a','code','pre']):continue
  val=str(node);matches=list(re.finditer(r'§(\d+(?:\.\d+)?)',val));last=0;parts=[]
  for m in matches:
   dest=headings.get(m[1]);
   if not dest:continue
   parts.append(NavigableString(val[last:m.start()]));a=soup.new_tag('a',href='../'+dest);a.string=m[0];parts.append(a);last=m.end()
  if parts:
   parts.append(NavigableString(val[last:]));node.replace_with(*parts)
 # Full-text search: heading and each top-level block / table row with direct anchors.
 current=e['title'];anchor=hs[0]['id'] if hs else 'main';blockno=0
 for child in list(soup.children):
  if not getattr(child,'name',None):continue
  if re.match(r'^h[1-6]$',child.name):current=child.get_text(' ',strip=True);anchor=child['id'];idx.append(dict(title=e['nav'],section=current,text=current,url=e['url']+'#'+anchor));continue
  blocks=child.find_all('tr') if child.get('class')==['table-wrap'] else [child]
  for block in blocks:
   t=block.get_text(' ',strip=True)
   if not t:continue
   blockno+=1; ident=f'block-{blockno}';block['id']=ident;idx.append(dict(title=e['nav'],section=current,text=t,url=e['url']+'#'+ident))
 # chapter toc
 toc=''.join(f'<a href="#{h["id"]}" class="{"indent" if h.name in ("h3","h4") else ""}">{E(h.get_text(" ",strip=True))}</a>' for h in hs[1:]);toc_html=f'<nav class="toc" aria-label="Оглавление страницы"><h2>На этой странице</h2>{toc}</nav>' if toc else ''
 pos=entries.index(e); prev=entries[pos-1] if pos else None;nxt=entries[pos+1] if pos+1<len(entries) else None
 pn='<nav class="page-nav">'+(f'<a href="../{prev["url"]}">← {E(prev["nav"])}</a>' if prev else '<span></span>')+(f'<a href="../{nxt["url"]}">{E(nxt["nav"])} →</a>' if nxt else '')+'</nav>'
 meta=f'<div class="doc-meta"><span class="chip">Строки оригинала {e["start"]}–{e["end"]}</span><a class="chip" href="../content/{e["file"]}">Markdown ↓</a><button class="chip" onclick="window.print()">Печать</button></div>'
 body=crumb(e['group'],e['nav'])+f'<div class="doc-layout"><article class="doc">{meta}{soup}{pn}</article>{toc_html}</div>'
 write(e['url'],e['nav'],body)
(ROOT/'assets/js/search-index.js').write_text('window.PANTHEON_INDEX = '+json.dumps(idx,ensure_ascii=False,separators=(',',':'))+';\n',encoding='utf-8')
# Home dashboard, intentionally separate from normative text.
metrics=''.join(f'<div class="metric"><b>{v}</b><span>{label}</span></div>' for v,label in [('5 × 5','PvPvE · две фракции'),('20','Героев · 120 действий'),('750 × 750','Метров · Грань Миров'),('4','Владыки стихий')])
tiles=[('◈','Игровой канон','Мир, фракции, форматы матча, драфт и правила победы.','pages/ch-01.html'),('✦','Герои','20 полных паспортов: навыки, мутации, контригра, анимации.','heroes.html'),('⌖','Грань Миров','Координаты, биомы, святилища, Фонтан и Разлом.','world.html'),('◉','Объективы','Приливы, лагеря, дары Владык и Влияние.','pages/ch-03.html'),('◇','Повелители','Алгоритм решений, директивы и честная информация.','pages/ch-05.html'),('⚙','Боевая система','Автозахват, точные формулы, статусы, обработчики.','pages/ch-09.html'),('▦','Технологии','Godot, рендеринг, сеть, оптимизация и ресурсы.','pages/ch-07.html'),('▤','Этапы производства','G0–G7, архитектура, последовательность и проверки.','pages/ch-08.html'),('✓','Контракты и QA','Инварианты, сетевой протокол и критерии приёмки.','pages/ch-24.html')]
body='<section class="hero-banner"><div><div class="eyebrow">Производственная спецификация · профиль 1.0</div><h1>Пантеон:<br>Воля Повелителей</h1><p>Энциклопедия командной Action RPG. От философии Света и Тьмы до детерминированной боевой симуляции, архитектуры сервера и критериев приёмки.</p><div class="actions"><a class="btn primary" href="pages/intro.html">Читать книгу →</a><a class="btn" href="heroes.html">Каталог героев</a></div></div></section><div class="metrics">'+metrics+'</div><div class="section-title"><h2>Исследовать проект</h2><span>Навигация по задачам</span></div><div class="tiles">'+''.join(f'<a class="tile" href="{url}"><span class="tile-icon" aria-hidden="true">{icon}</span><strong>{E(title)}</strong><p>{E(desc)}</p><span class="arrow">Открыть →</span></a>' for icon,title,desc,url in tiles)+'</div><div class="notice"><strong>Единый источник правил.</strong> Сайт сохраняет книгу без изменения игрового канона. Числа являются проектными параметрами, а не результатами тестирования. Приоритет правил указан в <a href="pages/rules.html">статусе спецификации</a>.</div><div class="section-title"><h2>Полнота документации</h2></div><div class="panel"><strong>'+str(len(entries))+' отдельных страниц исходного текста</strong><p>Все 24 основных раздела, приложения A–C, 20 героев, анимации и контракты. Доступен полный оригинал Markdown и отчёт о покрытии.</p><a href="coverage.html">Проверить сохранность материала →</a></div>'
home=ROOT/'index.html'
current=home.read_text(encoding='utf-8')
if 'class="portal-stage"' in current:
 current=re.sub(r'(<aside class="sidebar"[^>]*>)[\s\S]*?(</aside>)',lambda m:m[1]+nav('','index.html')+m[2],current,count=1)
 current=current.replace('Мир, фракции, режимы и условия победы.','Мир, фракции, Steam-пати, подбор и режимы матча.').replace('Движок, графика, сеть и оптимизация.','Godot 4.7.2, Terrain3D 1.1.0, GodotSteam и Steam Networking Sockets.').replace('G0–G7, архитектура и проверки.','G0–G8, Steam-релиз, рейтинг и проверки.').replace('57 страниц документации.',str(len(entries))+' страниц документации.').replace('Инварианты, протокол и критерии приёмки.','Инварианты, протокол Steam и критерии приёмки.')
 current=current.replace('Вступи в Грань Миров. Исследуй героев, правила и устройство командной PvPvE Action RPG.','Вступи в Грань Миров. Исследуй героев, правила и устройство командной PvPvE Action RPG для Windows PC через Steam.')
 home.write_text(current,encoding='utf-8')
else:
 write('index.html','Обзор',body)
# Hero catalogue
cards=[];icons=['♜','⚔','◎','✧','⟡']
for h in sorted(heroes,key=lambda h:(h['faction']!='Ангелы',roles.index(h['role']),h['app'])):
 e=by['hero-'+h['slug']];desc=re.search(r'\*\*(?:Роль в команде|Внешность):\*\*\s*([^\n]+)',e['body']);desc=desc[1].split('**')[0].strip() if desc else h['title']; desc=desc if len(desc)<175 else desc[:172]+'…';cards.append(f'<a class="hero-card {"demon" if h["faction"]=="Демоны" else "angel"}" href="{e["url"]}" data-faction="{h["faction"]}" data-role="{h["role"]}" data-search="{E(h["title"]+" "+desc)}"><div class="portrait" aria-hidden="true">{icons[roles.index(h["role"])]}</div><div class="role">{h["faction"]} · {h["role"]}</div><strong>{E(h["epithet"])}</strong><p>{E(desc)}</p><span class="chip">Приложение {h["app"]} · паспорт</span></a>')
body=crumb('Справочник','Герои','')+'<div class="doc"><div class="eyebrow">Ростер · 20 героев</div><h1>Каталог героев</h1><p>Десять Ангелов и десять Демонов. По два героя на каждую из пяти ролей в каждой фракции. Откройте паспорт, чтобы увидеть полный набор действий и улучшений.</p></div><div class="actions"><a class="btn" href="pages/appendix-a.html">Общие правила A</a><a class="btn" href="pages/appendix-c.html">Общие правила C</a><a class="btn" href="pages/animations.html">Анимации A</a><a class="btn" href="pages/ch-20.html">Особые контракты</a></div><div class="filters"><input id="hero-filter" type="search" placeholder="Имя, титул или описание" aria-label="Поиск героя"><select id="faction" aria-label="Фракция"><option value="">Все фракции</option><option>Ангелы</option><option>Демоны</option></select><select id="role" aria-label="Роль"><option value="">Все роли</option>'+''.join(f'<option>{r}</option>' for r in roles)+'</select></div><div class="section-title"><h2>Паспорта</h2><span id="hero-count">20 героев</span></div><div class="hero-grid">'+''.join(cards)+'</div><p id="hero-empty" class="empty" hidden>Нет героев с такими параметрами.</p><div class="notice">Символы ролей служат навигацией, это не утверждённые модели или концепт-арты.</div>'
write('heroes.html','Каталог героев',body)
# Coordinates sourced from §2 and §13. No fictitious camp coordinates.
points=[]
def point(id,name,x,z,symbol,info,url='pages/ch-13.html'):
 points.append(dict(id=id,name=name,x=x,z=z,symbol=symbol,info=info,url=url))
point('angels','База Ангелов',-315,-315,'A','Безопасная зона R25. Пять спавнов на дуге R6.','pages/ch-13.html');point('demons','База Демонов',315,315,'D','Безопасная зона R25, одинаковая общая высота баз.','pages/ch-13.html');point('fountain','Фонтан душ',0,0,'✦','Первый Прилив 06:00, затем каждые 5 минут. Радиус контроля 25 м.','pages/ch-03.html#s-3-1');point('rift','Разлом',-135,135,'◇','Открывается 08:00; радиус контроля 7 м.','pages/ch-03.html#s-3-2')
for id,name,x,z,symbol,tm in [('sea','Талассар · Море',-225,225,'≈','04:30–07:00'),('fire','Игнарат · Огонь',-285,285,'△','09:00–11:30'),('wind','Аэрион · Ветер',285,-285,'≋','13:30–16:00'),('earth','Грантор · Земля',225,-225,'◆','18:00–20:30')]:point(id,name,x,z,symbol,'Святилище. Окно Владыки '+tm+'. Дар 120 с после победы.','pages/ch-03.html#s-3-4')
for i,(x,z) in enumerate([(-250,-70),(70,-250),(250,70),(-70,250)],1):point('obelisk-'+str(i),'Обелиск '+str(i),x,z,str(i),'POI: R10, 2 с непрерывного посещения, LOS; +12 личного XP один раз.','pages/ch-04.html')
(ROOT/'assets/js/map-data.js').write_text('window.PANTHEON_POINTS = '+json.dumps(points,ensure_ascii=False)+';\n',encoding='utf-8')
# Map is a schematic with X right, Z down, all coordinates at specified scale.
svg='<svg viewBox="0 0 750 750" aria-hidden="true"><defs><linearGradient id="biome" x1="0" y1="0" x2="1" y2="1"><stop offset="0%" stop-color="#204b3d"/><stop offset="37%" stop-color="#2b5143"/><stop offset="46%" stop-color="#24546a"/><stop offset="54%" stop-color="#24546a"/><stop offset="64%" stop-color="#573638"/><stop offset="100%" stop-color="#66302f"/></linearGradient><pattern id="grid" width="75" height="75" patternUnits="userSpaceOnUse"><path d="M75 0H0V75" fill="none" stroke="#c2d5df" stroke-opacity=".23" stroke-width="1"/></pattern></defs><rect width="750" height="750" fill="url(#biome)"/><rect width="750" height="750" fill="url(#grid)"/><g font-family="system-ui" fill="#dce9ec" font-size="15" opacity=".7"><text x="16" y="25">−375, −375</text><text x="734" y="734" text-anchor="end">+375, +375</text><text x="90" y="155">АНГЕЛЫ</text><text x="485" y="625">ДЕМОНЫ</text><text x="380" y="330">ГРАНЬ МИРОВ</text></g>'
for p in points:
 r=25 if p['id'] in ['angels','demons','fountain'] else 7 if p['id']=='rift' else 18 if p['id'] in ['sea','fire','wind','earth'] else 10
 svg+=f'<circle cx="{p["x"]+375}" cy="{p["z"]+375}" r="{r}" fill="#f4e4b5" fill-opacity=".12" stroke="#f4e4b5" stroke-opacity=".65" stroke-dasharray="4 4"/>'
svg+='</svg>'; pins=''.join(f'<button class="map-pin" data-point="{p["id"]}" style="left:{(p["x"]+375)/7.5:.3f}%;top:{(p["z"]+375)/7.5:.3f}%" aria-label="{E(p["name"])}" title="{E(p["name"])}">{E(p["symbol"])}</button>' for p in points)
body=crumb('Мир','Карта','')+'<div class="doc"><div class="eyebrow">Техническая схема · X/Z</div><h1>Грань Миров</h1><p>750 × 750 м · 100 секторов по 75 м. Нажмите на объект, чтобы изучить координаты и открыть связанные правила.</p></div><div class="map-layout"><div><div class="map-stage" id="world-map">'+svg+pins+'</div><div class="legend"><span><i style="background:#2b5143"></i>Ангелы</span><span><i style="background:#24546a"></i>Центр</span><span><i style="background:#66302f"></i>Демоны</span><span>Сетка 75 м</span></div></div><aside class="panel map-panel"><h2 id="point-title">Фонтан душ</h2><span class="chip" id="point-coords">X 0 м · Z 0 м</span><p id="point-info">Первый Прилив 06:00.</p><a id="point-link" href="pages/ch-03.html">Правила объекта →</a><hr style="border:0;border-top:1px solid var(--line);margin:18px 0"><div class="map-list">'+''.join(f'<button data-point="{p["id"]}">{E(p["symbol"])} · {E(p["name"])}</button>' for p in points)+'</div></aside></div><div class="notice"><strong>Схема, не готовая геометрия.</strong> Координаты из §2 и §13; X направлен вправо, Z вниз. Границы биомов показаны условно. Не включены 30 точек лагерей: исходный CSV не приложен. Рельеф, тропы, лава и референсы не выдуманы.</div><div class="actions"><a class="btn" href="pages/ch-02.html">Мир и перемещение</a><a class="btn" href="pages/ch-13.html">Полный план мира</a><a class="btn" href="pages/ch-06.html">Художественный кодекс</a></div>'
write('world.html','Интерактивная карта',body)
# Audit manifest and page
manifest={'source':'source/master-book.md','sha256':hashlib.sha256(raw).hexdigest(),'bytes':len(raw),'lines':len(lines),'pages':len(entries),'tables':tables,'search_blocks':len(idx),'source_reconstructed_byte_for_byte':True,'fragments':[{k:e[k] for k in ['slug','file','start','end','url','title']}|{'sha256':hashlib.sha256((ROOT/'content'/e['file']).read_bytes()).hexdigest()} for e in entries],'missing_local_links':sorted(missing)}
(ROOT/'source/manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
body=crumb('Документация','Полнота','')+f'<div class="doc"><div class="eyebrow">Контроль источника</div><h1>Проверка полноты</h1><p>Книга разбита на непрерывные фрагменты. Их склейка в исходном порядке побайтно совпадает с загруженным Markdown. HTML представляет эти фрагменты, а дополнительные страницы служат навигацией.</p><div class="metrics"><div class="metric"><b>{len(lines)}</b><span>Строк оригинала</span></div><div class="metric"><b>{len(entries)}</b><span>Фрагментов</span></div><div class="metric"><b>{tables}</b><span>HTML-таблиц</span></div><div class="metric"><b>{len(idx)}</b><span>Блоков поиска</span></div></div><p><strong>SHA-256 оригинала:</strong> <code>{manifest["sha256"]}</code></p><div class="actions"><a class="btn primary" href="source/master-book.md" download>Исходный Markdown ↓</a><a class="btn" href="source/manifest.json">Манифест JSON</a></div><h2>Границы комплекта</h2><p>Получена только книга Markdown. Файлы data/, world/, references/, tests/, упомянутые в ней, не были приложены. Внешние ссылки не проверялись. Технические макеты и описания сохранены как написаны. Схема карты на сайте — самостоятельная визуализация известных координат, не оригинальный layout.svg.</p><h2>Покрытие оригинала</h2><div class="table-wrap"><table><thead><tr><th>Страница</th><th>Строки</th><th>Фрагмент</th></tr></thead><tbody>'+''.join(f'<tr><td><a href="{e["url"]}">{E(e["title"])}</a></td><td>{e["start"]}–{e["end"]}</td><td><a href="content/{e["file"]}">MD</a></td></tr>' for e in entries)+'</tbody></table></div></div>'
write('coverage.html','Проверка полноты',body)
print(json.dumps({k:v for k,v in manifest.items() if k!='fragments'},ensure_ascii=False,indent=2))
