import os,json,urllib.request,math
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
query = """query($login:String!) { user(login:$login) { contributionsCollection { contributionCalendar { totalContributions weeks { contributionDays { date weekday contributionCount } } } } } }"""
def get_calendar():
    body=json.dumps({"query":query,"variables":{"login":os.environ["PROFILE_LOGIN"]}}).encode()
    req=urllib.request.Request("https://api.github.com/graphql",data=body,headers={"Authorization":"Bearer "+os.environ["GH_TOKEN"],"Content-Type":"application/json","User-Agent":"K-VERSE contribution city"})
    with urllib.request.urlopen(req,timeout=30) as response:
        data=json.load(response)
    if data.get("errors"): raise RuntimeError("GitHub GraphQL returned errors: "+str(data["errors"]))
    return data["data"]["user"]["contributionsCollection"]["contributionCalendar"]
def draw_city(cal, destination):
    W,H=960,416; BG=(12,19,31); COL=(128,200,178); WHITE=(238,243,249); MUTED=(170,188,202)
    def mix(a,b,t): return tuple(int(x+(y-x)*t) for x,y in zip(a,b))
    def font(n,b=False): return ImageFont.truetype("DejaVuSans-Bold.ttf" if b else "DejaVuSans.ttf",n)
    weeks=cal["weeks"]; cells=[]
    for w,week in enumerate(weeks):
        for day in week["contributionDays"]:
            d=day["weekday"]; c=day["contributionCount"];x=60+w*14+(6-d)*11;y=168+w*3+d*10
            cells.append((y,x,w,c))
    peak=max([c[3] for c in cells]+[1])
    def frame(i):
        im=Image.new("RGB",(W,H),BG);d=ImageDraw.Draw(im)
        d.rounded_rectangle((1,1,W-2,H-2),radius=12,outline=(52,68,86),width=2)
        d.text((26,23),"Contribution Metropolis",font=font(29,True),fill=WHITE)
        d.text((28,65),"GitHub contribution calendar • one-year view",font=font(17),fill=MUTED)
        d.text((930,22),str(cal["totalContributions"]),font=font(32,True),fill=COL,anchor="rt")
        d.text((930,65),"visible contributions",font=font(16),fill=MUTED,anchor="rt")
        scan=int(i*len(weeks)/36)
        for y,x,w,c in sorted(cells):
            h=0 if not c else 5+round(70*math.sqrt(c/peak))
            a=(x,y);b=(x+10,y-5);cc=(x+20,y);dd=(x+10,y+5)
            strength=0 if not c else .25+.75*math.sqrt(c/peak)
            top=mix((30,47,56),COL,strength)
            if c and w==scan: top=mix(top,WHITE,.28)
            if h:
                d.polygon([a,dd,(dd[0],dd[1]-h),(a[0],a[1]-h)],fill=mix(BG,top,.45),outline=(35,65,65))
                d.polygon([dd,cc,(cc[0],cc[1]-h),(dd[0],dd[1]-h)],fill=mix(BG,top,.65),outline=(35,65,65))
            d.polygon([(xx,yy-h) for xx,yy in (a,b,cc,dd)],fill=top,outline=mix(BG,top,.62))
        # moving accent below the skyline, not a count
        d.rounded_rectangle((28,393,930,397),2,fill=(40,58,69))
        x=28+898*i/35
        d.rounded_rectangle((x,390,min(930,x+12),400),3,fill=COL)
        return im
    frames=[frame(i) for i in range(36)]
    destination=Path(destination);destination.parent.mkdir(parents=True,exist_ok=True)
    frames[0].save(destination,save_all=True,append_images=frames[1:],duration=110,loop=0,optimize=True,disposal=2)
if __name__=="__main__":
    draw_city(get_calendar(),"assets/divisions/contribution-city.gif")
