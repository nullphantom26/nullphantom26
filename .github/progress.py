import json
from datetime import datetime, timedelta, timezone, date
from pathlib import Path
from urllib.request import Request, urlopen

user = "Null.Phantom"
history = Path("assets/history.json")
card = Path("assets/tryhackme.svg")

def parse(data):
    if isinstance(data.get("data"), dict):
        data = data["data"]
    if isinstance(data.get("user"), dict):
        data = data["user"]
    if data.get("username","").casefold() != user.casefold() or data.get("isPrivateProfile"):
        raise ValueError("Check the public TryHackMe username and privacy settings")
    values = [data.get(k) for k in ("completedRoomsNumber","streak")]
    if any(type(v) is not int or v < 0 for v in values):
        raise ValueError("Unexpected public profile fields; retaining previous card")
    return values

def draw(rows):
    out = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 840 220" width="840" height="220"><rect width="840" height="220" rx="14" fill="#0d1117"/><g fill="#e6edf3" font-family="Arial,sans-serif">']
    def label(x,y,s,size=15,color="#aebaca"):
        out.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}">{s}</text>')
    label(24,30,"NULLPHANTOM   /   TRYHACKME",14,"#ff6878")
    if not rows:
        label(24,99,"Rooms completed   /   Current streak",26,"white")
        label(24,150,"Awaiting first sync · View Null.Phantom on TryHackMe",18)
    else:
        end = date.fromisoformat(max(rows))
        label(600,30,f"30 days ending {end}")
        for i,name in enumerate(["Rooms completed","Current streak · days"]):
            x = 24 + 420*i
            pts = sorted((29-(end-date.fromisoformat(d)).days,v[i]) for d,v in rows.items())
            low,high = min(v for _,v in pts),max(v for _,v in pts)
            label(x,86,pts[-1][1],36,"white")
            label(x,114,name,17)
            color = ["#ff6878","#81c8ed"][i]
            points = [(x+t*12,181-(v-low)*44/max(1,high-low)) for t,v in pts]
            coords = " ".join(f"{a},{b}" for a,b in points)
            out.append(f'<polyline points="{coords}" stroke="{color}" stroke-width="3" fill="none"/>')
            for a,b in points:
                out.append(f'<circle cx="{a}" cy="{b}" r="3" fill="{color}"/>')
            label(x,207,"First snapshot" if len(pts)==1 else f"Range   {low} – {high}",14)
    return "".join(out)+"</g></svg>"

if __name__ == "__main__":
    req = Request("https://tryhackme.com/api/v2/public-profile?username="+user,
                  headers={"Accept":"application/json","User-Agent":"nullphantom26-profile/1.0"})
    with urlopen(req,timeout=25) as res:
        stats = parse(json.load(res))
    today = datetime.now(timezone(timedelta(hours=5,minutes=30))).date()
    rows = json.loads(history.read_text()) if history.exists() else {}
    rows[today.isoformat()] = stats
    rows = {k:v for k,v in rows.items() if 0 <= (today-date.fromisoformat(k)).days < 30}
    svg = draw(rows)
    history.write_text(json.dumps(rows,indent=2)+"\n")
    card.write_text(svg)
