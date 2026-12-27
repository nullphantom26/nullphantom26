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
 # Language share by GitHub-reported bytes, across owned public non-forks.
 ranked=sorted(((k,n) for k,n in counts.items() if n>0),key=lambda pair:(-pair[1],pair[0]))
 if not ranked or not total:
  s+=t(384,122,'No language data reported yet',19,white,1)
  s+=t(384,154,'Source: GitHub Linguist · Public repositories',15,muted)
 else:
  shown=ranked[:5]
  if total>sum(n for _,n in shown):
   shown=ranked[:4]
   shown.append(('Other',total-sum(n for _,n in shown)))
  palette={'Python':'#63afff','Shell':'#78e4a6','JavaScript':'#f5cf69','HTML':'#ff896b','CSS':'#bc9afa','Other':'#9aadbf'}
  for i,(key,size) in enumerate(shown):
   pct=100*size/total
   y=148+(i-(len(shown)-1)/2)*37
   label=key if len(key)<=15 else key[:14]+'…'
   value='<0.1%' if pct<0.05 else f'{pct:.1f}%'
   color=palette.get(key,colors[i])
   s+=dot(390,y-5,color)+t(405,y,label,14)+box(544,y-12,252,11,'#263548',5)+t(878,y,value,15,muted,0,'end')
   s+='<g class="bar">'+box(544,y-12,2.52*pct,11,color,5)+'</g>'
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
 return svg(104,box(0,0,440,104)+'<g class="beam">'+box(0,0,88,2,cyan,1)+'</g>'+t(19,37,'▣',21,cyan)+t(49,37,name if len(name)<33 else name[:30]+'…',17,blue,1)+dot(25,75,cyan)+t(40,80,{'packet-tracer-topologies':'Star, mesh, tree and hybrid layouts','packet-tracer-networking':'LAN, WLAN, MAN, WAN and PAN'}.get(name,lang[0]['node']['name'] if lang else 'Repository'),14,muted)+t(420,80,f"☆  {r['stargazerCount']}      Forks  {r['forkCount']}",14,muted,0,'end'),440)
def tools():
 return Path('assets/phantom/security-tools-31.svg').read_text()
begin='<!-- nullphantom:start -->'
end='<!-- nullphantom:end -->'
def build(data):
 files={}
 def img(name,content,alt,width='100%'):
  if name=='dashboard':
   name='stats-'+hashlib.sha256(content.encode()).hexdigest()[:16]
  path='assets/phantom/'+name+'.svg'
  files[path]=content
  return f'<img src="{path}?v={hashlib.sha256(content.encode()).hexdigest()[:12]}" width="{width}" alt="{escape(alt)}">'
 parts=[begin,img('terminal',terminal(),'NullPhantom • Linux, networking and web security'),'## Languages and Tools',img('security-tools-31',tools(),'Python, Bash, JavaScript, HTML, CSS, Wireshark, Nmap, Cisco Packet Tracer, tcpdump, Ettercap, hping3, Netdiscover, ping, dig, Burp Suite, Metasploit, Hydra, OWASP ZAP, Gobuster, ffuf, sqlmap, John the Ripper, Hashcat, Nikto, Linux, Docker, Git, VirtualBox, SSH, Flask, SQLite')]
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
 if any(k.startswith('assets/phantom/stats-') for k in files):
  for p in Path('assets/phantom').glob('stats-*.svg'):
   if p.as_posix() not in files and re.fullmatch(r'stats-[0-9a-f]{16}\.svg',p.name) and hashlib.sha256(p.read_bytes()).hexdigest()[:16]==p.stem[6:]:
    p.unlink()
if __name__=='__main__':
 page=Path('README.md').read_bytes().decode()
 if page.count(begin)!=1 or page.count(end)!=1 or page.index(begin)>page.index(end):raise ValueError('Check profile markers')
 data=fetch()
 if os.environ.get('GITHUB_EVENT_NAME')=='push' and not any(r['languages']['totalSize'] for r in data[0]):
  import time
  time.sleep(30)
  data=fetch()
 block,files=build(data)
 save(page.split(begin)[0]+block+page.split(end)[1],files)
