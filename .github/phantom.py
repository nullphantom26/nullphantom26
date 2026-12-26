import os,json,urllib.request,math,datetime as dt,collections,hashlib
from html import escape
from pathlib import Path
user='nullphantom26'
cyan='#45e4df'
white='#e7eff8'
muted='#9aadbf'
blue='#80adff'
colors=[blue,'#78e4a6','#f5cf69','#ff896b','#bc9afa']
style="""<style>
@keyframes hop{0%,40%,100%{transform:translateY(0)}15%{transform:translateY(-6px)}25%{transform:translateY(1px)}}
@keyframes fillbar{0%{transform:scaleX(0)}25%,95%{transform:scaleX(1)}100%{transform:scaleX(0)}}
@keyframes draw{0%{stroke-dashoffset:1}50%,95%{stroke-dashoffset:0}100%{stroke-dashoffset:1}}
@keyframes pulse{0%,100%{opacity:.4}50%{opacity:1}}
@keyframes slide{from{transform:translateX(-100px)}to{transform:translateX(460px)}}
@keyframes rise{0%,100%{transform:translateY(0)}50%{transform:translateY(-5px)}}
@media(prefers-reduced-motion:no-preference){
.lift{animation:hop 4s ease-in-out infinite}
.bar{transform-box:fill-box;transform-origin:left center;animation:fillbar 9s ease-in-out infinite}
.trace{stroke-dasharray:1;animation:draw 9s ease-in-out infinite}
.glow{animation:pulse 2.5s ease-in-out infinite}
.beam{animation:slide 4s linear infinite}
.tile{animation:rise 4s ease-in-out infinite}
}
</style>"""
def terrain(days):
 s=box(0,0,900,294,'#0c1420')+t(25,36,'Contribution map',20,white,1)+t(875,35,'LAST 30 DAYS',13,muted,1,'end')
 peak=max(1,max(v for _,v in days))
 for i,(date,n) in enumerate(days):
  x=145+69*(i//3)-43*(i%3)
  y=107+10*(i//3)+24*(i%3)
  h=5+int(n*54/peak)
  a,b,c=('#233246','#192537','#141e30') if not n else ('#56eadd','#219994','#176565') if n>=peak/2 else ('#688ffd','#415eac','#2a4079')
  s+=f'<g transform="translate({x} {y})"><g class="{"tile" if n else ""}" style="animation-delay:-{(30-i)*.12}s"><title>{date} • {n}</title><path fill="{b}" d="M-40 {19-h}l61 9v{h}l-61 -9Z"/><path fill="{c}" d="M21 {28-h}l40 -22v{h}l-40 22Z"/><path fill="{a}" d="M-40 {-h}l40 -22 61 9 -40 22Z" transform="translate(0 19)"/><path fill="{b}" d="M-40 {19-h}l61 9v{h}l-61 -9Z"/></g></g>'
 s+=t(24,273,days[0][0],14,muted)+t(875,273,days[-1][0],14,muted,0,'end')
 for i,(label,col) in enumerate([('None','#394e69'),('Lower','#688ffd'),('Higher','#56eadd')]):
  s+=dot(315+i*100,267,col)+t(327+i*100,272,label,14,muted)
 return svg(294,s)

def svg(h,body,w=900):
 return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" font-family="DejaVu Sans, sans-serif" fill="{white}">'+style+body+'</svg>'
def box(x,y,w,h,c='#101822',r=10):
 return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{c}"/>'
def t(x,y,s,size=16,c=white,b=0,a='start',mono=False):
 font=' font-family="DejaVu Sans Mono,monospace"' if mono else ''
 return f'<text x="{x}" y="{y}" font-size="{size}" fill="{c}" font-weight="{700 if b else 400}" text-anchor="{a}"{font}>{escape(str(s))}</text>'
def dot(x,y,c,r=5):
 return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}"/>'
def terminal():
 s=box(0,0,900,244,'#101824')+box(0,0,900,42,'#1a2636')+box(0,32,900,10,'#1a2636',0)
 for i,c in enumerate(['#ff7788','#f6c769','#65d698']):s+=dot(25+i*21,21,c,6)
 s+='<g class="glow">'+dot(871,21,cyan,5)+'</g>'
 s+=t(450,27,'nullphantom  ~/security',15,muted,0,'middle',True)
 for i,(cmd,out) in enumerate([('whoami','Ayush Jakhmola  /  NullPhantom'),('cat focus.txt','Network security   ·   Linux   ·   Web security'),('cat toolkit.txt','Python   Bash   JavaScript   HTML   |   ip   ss   grep   tcpdump')]):
  y=73+i*60
  s+=f'<g><animate attributeName="opacity" values="0;1;1" keyTimes="0;{(1+i*22)/100};1" calcMode="discrete" dur="10s" repeatCount="indefinite"/>'+t(25,y,'phantom@linux',17,cyan,1,mono=True)+t(171,y,'~ $',17,blue,mono=True)+'</g>'
  for j,ch in enumerate(cmd):
   k=3+i*22+j
   s+=f'<g><animate attributeName="opacity" values="0;1;1" keyTimes="0;{k/100};1" calcMode="discrete" dur="10s" repeatCount="indefinite"/>'+t(219+10.3*j,y,ch,17,white,mono=True)+'</g>'
  s+=f'<g><animate attributeName="opacity" values="0;1;1" keyTimes="0;{(i*22+20)/100};1" calcMode="discrete" dur="10s" repeatCount="indefinite"/>'+t(25,y+25,out,16,'#c1cede',mono=True)+'</g>'
 return svg(244,s)
from html.parser import HTMLParser
import re
class Calendar(HTMLParser):
 def __init__(self):
  super().__init__()
  self.cells={}
  self.labels={}
  self.key=None
 def handle_starttag(self,tag,attrs):
  d=dict(attrs)
  if d.get('data-date'):
   key=d.get('id',d['data-date'])
   self.cells[key]=d['data-date']
   self.labels[key]=d.get('data-count') or d.get('aria-label') or d.get('title') or ''
  if tag=='tool-tip':
   self.key=d.get('for')
   if self.key:self.labels[self.key]=''
 def handle_data(self,value):
  if self.key:self.labels[self.key]+=value
 def handle_endtag(self,tag):
  if tag=='tool-tip':self.key=None
 def result(self):
  out={}
  for k,date in self.cells.items():
   value=self.labels.get(k,'').strip()
   match=re.match(r'^(No|[0-9,]+)(?:\s+contribution|$)',value,re.I)
   if match:out[date]=0 if match[1].lower()=='no' else int(match[1].replace(',',''))
  return out
def readurl(path,html=False):
 headers={'User-Agent':'NullPhantom-Profile','Accept-Language':'en-US'}
 if not html and os.environ.get('GH_TOKEN'):headers['Authorization']='Bearer '+os.environ['GH_TOKEN']
 url=('https://github.com/' if html else 'https://api.github.com/')+path
 with urllib.request.urlopen(urllib.request.Request(url,headers=headers),timeout=25) as f:
  return f.read().decode() if html else json.load(f)
def public_days():
 cal=Calendar()
 cal.feed(readurl('users/'+user+'/contributions',True))
 values=cal.result()
 if not values:raise ValueError('No dated contribution cells')
 last=dt.date.fromisoformat(max(values))
 if abs((last-dt.datetime.now(dt.timezone.utc).date()).days)>1:raise ValueError('Stale calendar')
 dates=[str(last-dt.timedelta(days=i)) for i in reversed(range(30))]
 return [(d,values[d]) for d in dates]
def rest_repos():
 items=[]
 for page in range(1,101):
  batch=readurl(f'users/{user}/repos?type=owner&sort=pushed&per_page=100&page={page}')
  items.extend(batch)
  if len(batch)<100:break
 repos=[]
 for r in items:
  if r['fork'] or r['private']:continue
  name=r['name']
  if not re.fullmatch(r'[A-Za-z0-9_.-]+',name):raise ValueError('Unexpected repository name')
  sizes=readurl(f'repos/{user}/{name}/languages')
  edges=[dict(size=n,node=dict(name=l)) for l,n in sizes.items()]
  repos.append(dict(name=name,stargazerCount=r['stargazers_count'],forkCount=r['forks_count'],isArchived=r['archived'],languages=dict(totalSize=sum(sizes.values()),edges=edges)))
 if not repos:raise ValueError('No public repositories returned')
 return repos
def fetch():
 if os.environ.get('GH_TOKEN'):
  try:
   repos,days=graphql()
   if len(days)==30 and repos:return repos,days
  except Exception as e:print('GraphQL failed, using public data:',e)
 repos=rest_repos()
 try:days=public_days()
 except Exception as e:
  if os.environ.get('GITHUB_ACTIONS') or Path('assets/phantom/terrain.svg').exists():raise
  print('Calendar unavailable. GitHub Actions will retry:',e)
  days=None
 return repos,days

def graphql():
 now=dt.datetime.now(dt.timezone.utc)
 start=(now-dt.timedelta(days=29)).strftime('%Y-%m-%dT00:00:00Z')
 query="""query($cursor:String,$start:DateTime!,$end:DateTime!){
 user(login:"nullphantom26"){
 contributionsCollection(from:$start,to:$end){contributionCalendar{weeks{contributionDays{date contributionCount}}}}
 repositories(first:50,after:$cursor,privacy:PUBLIC,ownerAffiliations:[OWNER],isFork:false,orderBy:{field:PUSHED_AT,direction:DESC}){
 pageInfo{hasNextPage endCursor}
 nodes{name stargazerCount forkCount isArchived languages(first:100,orderBy:{field:SIZE,direction:DESC}){totalSize edges{size node{name}}}}
 }}}"""
 repos=[]
 v=dict(start=start,end=now.strftime('%Y-%m-%dT%H:%M:%SZ'),cursor=None)
 while True:
  req=urllib.request.Request('https://api.github.com/graphql',json.dumps(dict(query=query,variables=v)).encode(),{'Authorization':'Bearer '+os.environ['GH_TOKEN'],'Content-Type':'application/json','User-Agent':'NullPhantom-Profile'})
  with urllib.request.urlopen(req,timeout=35) as f:data=json.load(f)
  if data.get('errors'):raise ValueError(data['errors'][0]['message'])
  u=data['data']['user']
  page=u['repositories']
  repos.extend(page['nodes'])
  if not page['pageInfo']['hasNextPage']:break
  v['cursor']=page['pageInfo']['endCursor']
 days={d['date']:d['contributionCount'] for w in u['contributionsCollection']['contributionCalendar']['weeks'] for d in w['contributionDays']}
 return repos,[(d,days[d]) for d in sorted(days) if start[:10]<=d<=v['end'][:10]]
def dashboard(repos,days,demo=False):
 if days is not None and len(days)!=30:raise ValueError('Incomplete calendar')
 counts=collections.Counter()
 total=0
 for repo in repos:
  total+=repo['languages']['totalSize']
  for e in repo['languages']['edges']:counts[e['node']['name']]+=e['size']
 s=box(0,0,348,253)+box(360,0,540,253)
 s+=t(24,36,'Public projects',20,white,1)+t(384,36,'Languages',20,white,1)+t(877,35,'BY CODE SIZE',12,muted,1,'end')
 for i,(label,n) in enumerate([('Repositories',len(repos)),('Stars received',sum(r['stargazerCount'] for r in repos)),('Forks received',sum(r['forkCount'] for r in repos))]):
  y=90+i*58
  s+=t(25,y,label,16,muted)+t(321,y,n,25,cyan,1,'end')
  if i<2:s+=box(25,y+18,297,1,'#273442',0)
 rows=[('Python','Python'),('Shell','Shell / Bash'),('JavaScript','JavaScript'),('HTML','HTML')]
 rows.append(('Other',None))
 for i,(key,label) in enumerate(rows):
  pct=100*(counts[key] if label else total-sum(counts[k] for k,_ in rows[:-1]))/total if total else 0
  y=74+37*i
  s+=dot(390,y-5,colors[i])+t(405,y,label or key,15)+box(526,y-12,275,11,'#263548',5)+t(878,y,f'{pct:.1f}%' if total else '—',15,muted,0,'end')
  if pct:s+='<g class="bar">'+box(526,y-12,2.75*pct,11,colors[i],5)+'</g>'
 if days is None:return svg(253,s)
 s+=box(0,265,900,289)+t(24,303,'Contributions',20,white,1)+t(876,303,str(sum(v for _,v in days))+'  /  30 days',17,cyan,1,'end')
 peak=max(4,math.ceil(max(v for _,v in days)/4)*4)
 for j in range(5):
  y=493-39*j
  s+=box(57,y,812,1,'#263548',0)+t(43,y+5,peak*j//4,13,muted,0,'end')
 pts=[]
 for i,(d,n) in enumerate(days):
  x=57+i*28
  pts.append((x,493-156*n/peak))
  if i in (0,6,12,18,24,29):s+=t(x,529,dt.date.fromisoformat(d).strftime('%d %b'),13,muted,0,'middle')
 xy=' '.join(f'{x},{y}' for x,y in pts)
 s+=f'<defs><linearGradient id="fade" x2="0" y2="1"><stop stop-color="{cyan}" stop-opacity=".35"/><stop offset="1" stop-color="{cyan}" stop-opacity=".02"/></linearGradient></defs><polygon points="57,493 {xy} 869,493" fill="url(#fade)"/><polyline class="trace" pathLength="1" points="{xy}" fill="none" stroke="{cyan}" stroke-width="3" stroke-linejoin="round"/>'
 for x,y in pts:s+='<g class="glow">'+dot(x,y,cyan,3.5)+'</g>'
 s+=t(2,582,'SAMPLE DATA   /   DESIGN PREVIEW' if demo else 'Public repositories excluding forks   ·   Calendar through '+days[-1][0]+' UTC',14,'#f5cf69' if demo else muted,1 if demo else 0)
 return svg(593,s)
def card(r):
 name=r['name']
 lang=r['languages']['edges']
 return svg(104,box(0,0,440,104)+'<g class="beam">'+box(0,0,88,2,cyan,1)+'</g>'+t(19,37,'▣',21,cyan)+t(49,37,name if len(name)<33 else name[:30]+'…',17,blue,1)+dot(25,75,cyan)+t(40,80,lang[0]['node']['name'] if lang else 'Repository',14,muted)+t(420,80,f"☆  {r['stargazerCount']}      Forks  {r['forkCount']}",14,muted,0,'end'),440)
def tools():
 groups=[('Programming, markup and scripting','Python Bash JavaScript HTML CSS'),('Networking and packet analysis','Wireshark tcpdump Packet-Tracer ping dig'),('Linux and development tools','Linux Git Docker VirtualBox SSH')]
 icons=[
 '<path fill="#5096ce" d="M12 19V9Q12 2 24 2T36 9V20Q36 24 31 24H18Q10 24 10 34H7Q1 34 1 23T8 12H24V10H12Z"/>'+dot(18,7,white,2),
 box(2,5,44,38,'#243a40',7)+t(24,31,'>_',22,'#72efac',1,'middle',True),
 box(3,3,42,42,'#f7dc46',3)+t(41,39,'JS',23,'#151721',1,'end'),
 *['<path d="M4 3H44L40 41L24 46L8 41Z" fill="'+c+'"/>'+t(24,34,n,30,white,1,'middle') for c,n in [('#f16638','5'),('#348ee3','3')]],
 '<path fill="#58baff" d="M1 41Q16 9 46 4Q30 19 42 41Z"/><path d="M4 40Q17 12 43 6" fill="none" stroke="#b6eeff" stroke-width="3"/>',
 '<path stroke="#56e1c9" stroke-width="3" fill="none" d="M0 26H10L16 13L23 39L30 6L35 26H48"/>',
 '<path stroke="#55ccf2" stroke-width="3" fill="none" d="M24 11L7 37H41Z"/>'+''.join(dot(x,y,'#70c8fa',7) for x,y in [(24,10),(8,37),(40,37)]),
 dot(24,24,'#24394b',22)+dot(24,24,'#6ae4af',15)+dot(24,24,'#24394b',12)+dot(24,24,'#6ae4af',5),
 '<circle cx="19" cy="19" r="15" stroke="#b29aff" stroke-width="4" fill="none"/><path d="M30 30L44 44" stroke="#b29aff" stroke-width="6"/>'+t(19,23,'A',13,white,1,'middle'),
 dot(24,14,'#253143',13)+dot(24,29,'#253143',18)+dot(24,30,white,13)+dot(20,12,white,3)+dot(28,12,white,3)+box(18,15,12,5,'#ffc548',3)+box(6,39,16,6,'#ffc548',3)+box(26,39,16,6,'#ffc548',3),
 '<path fill="#f25639" d="M24 0L48 24L24 48L0 24Z"/><path stroke="#fff" stroke-width="3" d="M13 11L33 31M20 18V35"/>'+dot(20,18,white,4)+dot(20,35,white,4)+dot(33,31,white,4),
 ''.join(box(3+8*i,21-8*j,7,7,'#349dfb',1) for i in range(5) for j in range([1,2,3,2,1][i]))+'<path fill="#349dfb" d="M1 30H39L45 22L48 28L42 32Q14 56 1 30"/>',
 '<path fill="#558dd1" d="M24 1L45 12V36L24 47L3 36V12Z"/><path stroke="#c7e4ff" stroke-width="2" fill="none" d="M3 12L24 24L45 12M24 24V47"/>',
 '<rect x="12" y="4" width="24" height="32" rx="12" stroke="#77e4bd" stroke-width="4" fill="none"/>'+box(6,20,36,25,'#77e4bd',5)+dot(24,31,'#122434',4)]
 icons[0]+='<g transform="rotate(180 24 24)">'+icons[0].replace('#5096ce','#ffd65c')+'</g>'
 s=''
 for j,(title,names) in enumerate(groups):
  y=149*j
  s+=t(3,y+23,title,19,white,1)+box(0,y+40,900,94,'#384453',1)
  for i,name in enumerate(names.split()):
   x=180*i
   s+=box(x+1,y+41,179 if i<4 else 178,92,'#0d1117' if j!=1 else '#141c26',0)+f'<g transform="translate({x+66} {y+50})"><g class="lift" style="animation-delay:-{(15-j*5-i)*.16}s">'+icons[j*5+i]+'</g></g>'+t(x+90,y+121,name.replace('-',' '),15,white,0,'middle')
 return svg(447,s)
begin='<!-- nullphantom:start -->'
end='<!-- nullphantom:end -->'
def build(data):
 files={}
 def img(name,content,alt,width='100%'):
  path='assets/phantom/'+name+'.svg'
  files[path]=content
  return f'<img src="{path}?v={hashlib.sha256(content.encode()).hexdigest()[:12]}" width="{width}" alt="{escape(alt)}">'
 parts=[begin,img('terminal',terminal(),'NullPhantom • Linux, networking and web security'),'<details open>\n<summary><h2>Languages and Tools</h2></summary><br>',img('tools',tools(),'Python, Bash, JavaScript, HTML, CSS, Wireshark, tcpdump, Packet Tracer, ping, dig, Linux, Git, Docker, VirtualBox, SSH'),'</details>']
 if data:
  repos,days=data
  parts.extend(['## Stats and Activity',img('dashboard',dashboard(repos,days),'Public projects, languages and 30-day contributions')])
  if not days:parts.append('Contribution graph and 3D map pending the first calendar sync.')
  else:parts.append(img('terrain',terrain(days),'3D contributions, last 30 days'))

  cards=[]
  for i,r in enumerate([r for r in repos if r['name'].lower()!=user and not r['isArchived']][:4]):
   n=r['name']
   cards.append(f'<a href="https://github.com/{user}/{n}">'+img('repo'+str(i),card(r),n,'49%')+'</a>')
  if cards:parts[2:2]=['## Recently updated repositories','<p align="center">\n'+'\n'.join(cards)+'\n</p>']
 parts+=[f'<p align="center"><a href="https://github.com/{user}?tab=repositories"><img src="assets/phantom/footer/explore.svg" alt="Explore all repositories" width="245"></a></p>',end]
 return '\n\n'.join(parts),files
def save(page,files):
 for name,content in files.items():
  p=Path(name)
  p.parent.mkdir(exist_ok=True,parents=True)
  p.write_text(content)
 Path('README.md').write_bytes(page.encode())
if __name__=='__main__':
 page=Path('README.md').read_bytes().decode()
 if page.count(begin)!=1 or page.count(end)!=1 or page.index(begin)>page.index(end):raise ValueError('Check profile markers')
 block,files=build(fetch())
 save(page.split(begin)[0]+block+page.split(end)[1],files)
