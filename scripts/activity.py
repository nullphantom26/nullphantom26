import datetime as dt
import json, subprocess, pathlib, re, sys
from zoneinfo import ZoneInfo

def render(days):
    peak = max(2, max(days.values()))
    peak += peak % 2
    points = [(60+i*26,187-124*v/peak) for i,v in enumerate(days.values())]
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="860" height="240" viewBox="0 0 860 240">',
           '<rect width="860" height="240" rx="14" fill="#0d1117"/>',
           '<g font-family="Arial,sans-serif" font-size="14" fill="#aabaca">',
           '<text x="25" y="32" font-size="17" fill="#eef7ff">Contributions · Last 30 days</text>',
           f'<text x="825" y="32" text-anchor="end" fill="#34e6ef">{sum(days.values())} contributions</text>']
    for v in [0,peak//2,peak]:
        y=187-124*v/peak
        svg.append(f'<path d="M60 {y}H814" stroke="#263544"/><text x="45" y="{y+5}" text-anchor="end">{v}</text>')
    line=' '.join(f'{x},{y:.2f}' for x,y in points)
    svg.append(f'<polygon points="60,187 {line} 814,187" fill="#0dddeb" opacity=".10"/><polyline points="{line}" fill="none" stroke="#23e3ef" stroke-width="2.5" stroke-linejoin="round"/>')
    for i,((day,v),(x,y)) in enumerate(zip(days.items(),points)):
        if v:
            svg.append(f'<circle cx="{x}" cy="{y}" r="4" fill="#bffbff"><title>{day} · {v}</title></circle>')
        if i in [0,6,12,18,24,29]:
            svg.append(f'<text x="{x}" y="217" text-anchor="middle">{day:%d %b}</text>')
    return ''.join(svg)+'</g></svg>'

DAY = dt.timedelta(days=1)

def stats(data,today):
    best=run=total=0
    last=None
    for day,value in sorted(data.items()):
        if day>today: continue
        if value:
            run=run+1 if last==day-DAY else 1
            best=max(run,best)
            last=day
            total+=value
    return total,run if last and last>=today-DAY else 0,best

def card(data,today):
    total,current,best=stats(data,today)
    end=max(data)
    def label(x,y,t,size=15,c='#b1c4d1',weight=400):
        return f'<text x="{x}" y="{y}" font-size="{size}" fill="{c}" font-weight="{weight}">{t}</text>'
    def unit(n):
        return 'day' if n==1 else 'days'
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="860" height="204" viewBox="0 0 860 204">
<title>{total} contributions · {current} current · {best} longest</title>
<rect width="860" height="204" fill="#0d1117" rx="14"/>
<path d="M284 39V144 M576 39V144 M32 164H828" stroke="#243846"/>
<g text-anchor="middle" font-family="Arial,sans-serif">
<circle cx="430" cy="68" r="46" fill="#0b202b" stroke="#14404b" stroke-width="3"/>
<circle cx="430" cy="68" r="46" fill="none" stroke="#29e6ef" stroke-width="3" stroke-dasharray="266 24" stroke-linecap="round" transform="rotate(-76 430 68)"/>
<circle cx="430" cy="22" r="4" fill="#79fcff"/>
{label(142,85,f'{total:,}',36,'#eafaff',700)}
{label(142,138,'Total contributions',17)}
{label(430,80,current,34 if current<1000 else 26,'#69faff',700)}
{label(430,138,'Current streak · '+unit(current),17,'#43e6ee')}
{label(718,85,best,36,'#eafaff',700)}
{label(718,138,'Longest streak · '+unit(best),17)}
{label(430,189,f'GitHub calendar   ·   {min(data):%d %b %Y} – {end:%d %b %Y}',14)}
</g></svg>"""

def calendar(today):
    query='''query($start: DateTime!, $end: DateTime!) {
      user(login:"nullphantom26"){contributionsCollection(from:$start,to:$end){
        contributionCalendar{weeks{contributionDays{date contributionCount}}}
      }}
    }'''
    data={}
    created=subprocess.check_output(['gh','api','users/nullphantom26','--jq','.created_at'],text=True)
    start=dt.date.fromisoformat(created[:10]).replace(day=1)
    while start<=today:
        end=min(today,start+364*DAY)
        result=json.loads(subprocess.check_output(['gh','api','graphql','-f','query='+query,
            '-f',f'start={start}T00:00:00Z','-f',f'end={end}T23:59:59Z']))
        weeks=result['data']['user']['contributionsCollection']['contributionCalendar']['weeks']
        for week in weeks:
            for d in week['contributionDays']:
                date=dt.date.fromisoformat(d['date'])
                if start<=date<=end:
                    data[date]=d['contributionCount']
        start=end+DAY
    if not data or max(data)<today-DAY or len(data)!=(max(data)-min(data)).days+1:
        raise ValueError('Incomplete GitHub calendar. Keeping previous graphs.')
    return data

def main():
    today=dt.datetime.now(ZoneInfo('Asia/Kolkata')).date()
    data=calendar(today)
    end=max(data)
    days={end-i*DAY:data.get(end-i*DAY,0) for i in reversed(range(30))}
    images={'activity':render(days),'streak':card(data,today)}
    path=pathlib.Path('README.md')
    if '--install' in sys.argv:
        old=path.read_text()
        new,n=re.subn(r'<img\b[^>]*src="https://streak-stats\.demolab\.com/[^"]*"[^>]*>',
            '<img width="100%" alt="GitHub contributions, current streak and longest streak" src="assets/streak.svg">',old)
        if (n!=1 and 'assets/streak.svg' not in old) or 'assets/activity.svg' not in old:
            raise ValueError('Unexpected README format. No changes made.')
    for key,svg in images.items():
        pathlib.Path(f'assets/{key}.svg').write_text(svg)
    if '--install' in sys.argv:
        path.write_text(new)

    # Version only the two generated images when their content changes.
    import hashlib
    page=path.read_text()
    for key,svg in images.items():
        tag=hashlib.sha256(svg.encode()).hexdigest()[:12]
        page,n=re.subn(r'assets/'+key+r'\.svg(?:\?v=[0-9a-f]+)?',f'assets/{key}.svg?v={tag}',page)
        if n!=1:
            raise ValueError('Unexpected image reference: '+key)
    if page!=path.read_text():
        path.write_text(page)
    print('Contributions, current days, longest days:',stats(data,today))
if __name__=='__main__':
    main()
