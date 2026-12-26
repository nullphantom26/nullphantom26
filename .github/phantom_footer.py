from pathlib import Path
import re,os,subprocess,urllib.request,xml.etree.ElementTree as ET
from html import escape
base=Path('assets/phantom/footer')
url='https://komarev.com/ghpvc/?username=nullphantom26&color=126964&style=flat-square&label=Views&abbreviated=false'
def svg(w,h,art):
 return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" font-family="DejaVu Sans,sans-serif">'+art+'</svg>'
def badge(label,c,icon,w=176):
 art=f'<rect x="1" y="1" width="{w-2}" height="40" rx="7" stroke="{c}" stroke-opacity=".52" fill="#101923"/><g fill="none" stroke="{c}" stroke-width="2" stroke-linejoin="round" stroke-linecap="round"><animateTransform attributeName="transform" type="translate" values="0 0;0 -2;0 0" dur="2s" repeatCount="indefinite"/>{icon}</g><text x="{w/2+14}" y="26" text-anchor="middle" font-size="14" font-weight="bold" fill="#e8eff9">{label}</text><rect y="40" width="31" height="1.5" fill="{c}"><animate attributeName="x" values="8;{w-39};8" dur="3s" repeatCount="indefinite"/></rect>'
 return svg(w,42,art)
def hackers(value):
 s=''
 for i,ch in enumerate(value):
  c=['#4df6cd','#67c8ff','#a697ff','#5de8ef','#67ec9c','#67c8ff','#4df6cd'][i%7]
  s+=f'''<g transform="translate({54*i},6)">
<ellipse cx="27" cy="99" rx="22" ry="3" fill="#192734"/>
<path fill="#1e3043" stroke="#42576c" stroke-width="2" d="M12 60H42V91H31L27 75L23 91H12Z"/>
<path fill="{c}" d="M9 91H23V96H6V93H9ZM31 91H45V93H48V96H31Z"/>
<g><animateTransform attributeName="transform" type="translate" values="0 0;0 -3;0 0" dur="2.4s" begin="-{i*.28}s" repeatCount="indefinite"/>
<path fill="#182637" stroke="{c}" stroke-width="1.7" d="M5 28V17H9V10H14V5H21V2H33V5H40V10H45V17H49V35L43 41L51 50V65H3V50L11 41L5 35Z"/>
<path fill="#080e19" d="M10 23L17 15L27 12L37 15L44 23V33L36 40H18L10 33Z"/>
<path stroke="{c}" stroke-width="3" d="M15 25l8 2m8 0l8 -2"><animate attributeName="opacity" values="1;1;0;1;1" keyTimes="0;.7;.72;.74;1" dur="{3+i*.23}s" repeatCount="indefinite"/></path>
<path d="M22 34h10" stroke="#65758b" stroke-width="2"/>
<rect x="8" y="41" width="38" height="33" rx="3" fill="#111c2a" stroke="{c}" stroke-width="2"/>
<text x="27" y="67" font-size="26" font-weight="bold" font-family="DejaVu Sans Mono,monospace" text-anchor="middle" fill="{c}">{ch}</text>
<path fill="#748ba4" d="M3 53H12V62H3ZM42 53H51V62H42Z"/>
</g></g>'''
 return svg(len(value)*54,110,s)
def count():
 req=urllib.request.Request(url,headers={'User-Agent':'NullPhantom-Profile'})
 with urllib.request.urlopen(req,timeout=12) as res:root=ET.fromstring(res.read(150000))
 for el in reversed(list(root.iter())):
  if el.tag.endswith('}text'):
   text=''.join(el.itertext()).strip().replace(',','')
   if text.isdigit():return str(int(text)).zfill(7)
 raise ValueError('Unreadable badge')
def update():
 try:value=count()
 except Exception as e:
  print('Counter unavailable, keeping previous snapshot.',type(e).__name__)
  if (base/'hackers.svg').exists():return
  value='-------'
 (base/'hackers.svg').write_text(hackers(value))
def art():
 icons=[
 ('tryhackme','TryHackMe','#ff687c','<path d="M14 29h19a6 6 0 0 0 0-12 9 9 0 0 0-17 2 5 5 0 0 0-2 10Z"/><path d="M21 21l3 3 -3 2m6 0h3"/>','https://tryhackme.com/p/Null.Phantom'),
 ('htb','Hack The Box','#9fef00','<path d="M23 9l11 6v12l-11 6 -11 -6V15ZM12 15l11 6 11 -6M23 21v12"/>','https://profile.hackthebox.com/'),
 ('portswigger','PortSwigger','#ff9149','<path d="M18 10h-5v22h5m11 0h5V10h-5M26 9l-8 13h10l-8 11"/>','https://portswigger.net/users/youraccount/personaldetails'),
 ('picoctf','picoCTF','#72bfff','<path d="M14 33V10m0 2q6 -5 11 0t10 0v12q-5 4 -10 0t-11 0"/>','https://learn.cylabacademy.org/profile')]
 files={'explore':badge('Explore all repositories →','#4ee6df','<path d="M14 10h17v21H14a3 3 0 0 1 0-6h17M11 28V13q0 -3 3 -3m3 5h8"/>',274)}
 links=[]
 for key,title,c,path,href in icons:
  files[key]=badge(title,c,path)
  links.append(f'<a href="{href}"><img src="{base}/{key}.svg" alt="{title}" width="22%"></a>')
 return files,'\n'.join(links)
def install():
 os.chdir(Path.home()/'nullphantom26')
 def git(*a):return subprocess.check_output(['git',*a],text=True).strip()
 if not re.fullmatch(r'(?:https://github.com/|git@github.com:)nullphantom26/nullphantom26(?:\.git)?/?',git('remote','get-url','origin'),re.I):raise SystemExit('Unexpected repo')
 if git('branch','--show-current')!='main' or git('status','--porcelain','--untracked-files=no'):raise SystemExit('Expected a clean main branch')
 readme=Path('README.md')
 workflow=Path('.github/workflows/phantom.yml')
 script=Path('.github/phantom.py')
 counter=Path('.github/phantom_footer.py')
 if any(p.is_symlink() for p in [readme,script,workflow,base,*base.parents,*workflow.parents]) or base.exists() or counter.exists() or counter.is_symlink():raise SystemExit('Existing footer or unexpected file path')
 page=readme.read_bytes().decode()
 w=workflow.read_text()
 code=script.read_text()
 old='<b>Explore all repositories →</b>'
 new=f'<img src="{base}/explore.svg" alt="Explore all repositories" width="245">'
 if code.count(old)!=1 or page.count(old)!=1 or w.count('git add README.md assets/phantom')!=1:raise SystemExit('Different profile version. No changes made.')
 if page.count('<!-- nullphantom:end -->')!=1 or not re.search(r'(?:#+\s*Connect|<h\d[^>]*>\s*Connect)',page.split('<!-- nullphantom:end -->')[1],re.I):raise SystemExit('Connect section missing')
 files,links=art()
 extra=f"""

<!-- phantom-connect -->
<p align="center">
{links}
</p>

😊 ***I enjoy meeting people who share my interest in networking and security. Feel free to say hello!***

## 👀 Visitor Count

<img src="{base}/hackers.svg" width="350" alt="Daily profile view snapshot">

<img src="{escape(url)}" alt="Profile views"> · <sub>Hacker digits refresh daily.</sub>
"""
 w=w.replace('git add README.md assets/phantom','python3 .github/phantom_footer.py --refresh\n          git add README.md assets/phantom')
 code=code.replace(old,new)
 compile(code,str(script),'exec')
 for v in files.values():ET.fromstring(v)
 base.mkdir()
 for k,v in files.items():(base/(k+'.svg')).write_text(v)
 counter.write_text(Path(__file__).read_text())
 update()
 workflow.write_text(w)
 script.write_text(code)
 readme.write_bytes((page.replace(old,new)+extra).encode())
 subprocess.run(['git','add','--',str(readme),str(script),str(counter),str(workflow),str(base)],check=True)
 print('Footer staged. Existing Connect links preserved.')
if __name__=='__main__':
 import sys
 if sys.argv[1:]==['--refresh']:update()
 else:install()
