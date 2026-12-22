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

def main():
    today=dt.datetime.now(ZoneInfo('Asia/Kolkata')).date()
    query='query {user(login:"nullphantom26"){contributionsCollection{contributionCalendar{weeks{contributionDays{date contributionCount}}}}}}'
    result=json.loads(subprocess.check_output(['gh','api','graphql','-f','query='+query]))
    weeks=result['data']['user']['contributionsCollection']['contributionCalendar']['weeks']
    data={dt.date.fromisoformat(d['date']):d['contributionCount'] for w in weeks for d in w['contributionDays']}
    end=min(today,max(data))
    if (today-end).days>1:
        raise ValueError('Calendar is out of date')
    days={d:data[d] for d in [end-dt.timedelta(days=i) for i in reversed(range(30))]}
    svg=render(days)
    path=pathlib.Path('README.md')
    if '--install' in sys.argv:
        old=path.read_text()
        new,n=re.subn(r'https://github-readme-activity-graph\.vercel\.app/graph\?username=nullphantom26[^)\s]*','assets/activity.svg',old)
        if n!=1:
            raise ValueError('Expected exactly one original graph URL. README unchanged.')
    pathlib.Path('assets').mkdir(exist_ok=True)
    pathlib.Path('assets/activity.svg').write_text(svg)
    if '--install' in sys.argv:
        path.write_text(new)
    for day,v in list(days.items())[-3:]:
        print(day, v, 'contributions')
if __name__=='__main__':
    main()
