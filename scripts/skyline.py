"""Render a rolling year of GitHub contributions as a night train route."""
from datetime import date, timedelta
from pathlib import Path
from random import Random
import json
import math
import sys

calendar = json.load(sys.stdin)['data']['user']['contributionsCollection']['contributionCalendar']
days = [day for week in calendar['weeks'] for day in week['contributionDays']][-364:]
assert len(days) == 364
dates = [date.fromisoformat(day['date']) for day in days]
assert all(b-a == timedelta(days=1) for a,b in zip(dates, dates[1:]))
counts = [int(d['contributionCount']) for d in days]
weeks = [sum(counts[i:i+7]) for i in range(0,364,7)]
assert sum(weeks) == sum(counts)
rng = Random(28)
r = rng.randint
sky = ['''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 350" width="1200" height="350">
<title>Weekly contributions over the last 52 weeks</title>
<defs>
<linearGradient id="sky" x2="0" y2="1"><stop stop-color="#090a17"/><stop offset=".55" stop-color="#182454"/><stop offset=".81" stop-color="#92436b"/><stop offset="1" stop-color="#0f1223"/></linearGradient>
<linearGradient id="beam"><stop stop-color="#fff4b9" stop-opacity=".9"/><stop offset="1" stop-color="#ffae45" stop-opacity="0"/></linearGradient>
<pattern id="windows" width="6" height="7" patternUnits="userSpaceOnUse"><rect width="4" height="3" fill="#89dffa"/></pattern>
<pattern id="amber" width="6" height="7" patternUnits="userSpaceOnUse"><rect width="4" height="3" fill="#ff9b54"/></pattern>
<pattern id="car" width="110" height="34" patternUnits="userSpaceOnUse">
<path fill="#111221" d="M0 0h110v34H0z"/><rect y="1" width="108" height="28" rx="3" fill="#7685ad"/>
<path stroke="#ffc477" stroke-width="11" stroke-dasharray="13 5" d="M4 12h103"/>
<path stroke="#ff602a" stroke-width="4" d="M0 23h108"/>
<path stroke="#201b34" stroke-width="3" d="M36 3v25m36 0V3"/>
<path stroke="#0d0c20" stroke-width="10" d="M41 14h8m29 0h6M11 14h5"/>
</pattern>
</defs>
<style>
@keyframes rail{from{transform:translateX(-600px)}to{transform:translateX(1230px)}}
@keyframes signal{0%,65%,100%{opacity:.95}75%,95%{opacity:.15}}
@keyframes appear{from{transform:scaleY(.05)}to{transform:scaleY(1)}}
@keyframes wake{0%,100%{opacity:.18}50%{opacity:.84}}
@keyframes fly{from{transform:translate(-20px,0)}to{transform:translate(1210px,-55px)}}
.train{animation:rail 10s linear -4s infinite}.red{animation:signal 2s infinite}
.tower{transform-origin:0 268px;animation:appear .85s ease-out backwards}
.wake{animation:wake 4s ease-in-out infinite}.plane{animation:fly 21s linear -9s infinite}
@media(prefers-reduced-motion:reduce){*{animation:none!important}.train{transform:translateX(163px)}}
</style>
<rect width="1200" height="350" fill="url(#sky)"/>''']
add = sky.append
def box(x,y,w,h,c,extra=''):
    add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}" {extra}/>')
for _ in range(152):
    box(r(0,1200),r(0,220),r(1,2),2,'#a6e2ff',f'opacity=".{r(2,8)}"')
add('<g class="plane"><path d="M0 94h70l7 2H0" fill="#95d8ff"/><circle cx="76" cy="95" r="3" fill="#ff6930" class="red"/></g>')
for layer in range(3):
    x=0
    while x<1200:
        w=r(14,53)
        y=r(160,226)+layer*20
        color=['#34325e','#22234a','#171831'][layer]
        box(x,y,w,290-y,color)
        box(x+6,y-7,6,8,color)
        for _ in range(5):
            box(x+r(1,w-5),y+r(2,35),4,2,'#7d7996')
        x+=w
# Occupied weeks are aligned to the same baseline, with square-root scaling.
for i,n in enumerate(weeks):
    x=28+i*22
    h=round(195*math.sqrt(n/max(1,max(weeks))))
    y=268-h
    if not n:
        box(x,265,18,3,'#726694')
        continue
    add(f'<g class="tower" style="animation-delay:{i*.032:.3f}s"><title>{dates[7*i]} · {n} contributions</title>')
    warm=n>=100
    neon='#ff8952' if warm else '#51cee9'
    box(x,y,19,h,'#0d1027')
    box(x,y,19,2,neon)
    box(x+1,y+3,16,max(1,h-4),'url(#amber)' if warm else 'url(#windows)',f'opacity=".{r(3,9)}"')
    if h>60:
        box(x+3,y-7,11,7,'#101023')
        box(x+8,y-17,2,13,'#111528')
        box(x+7,y-19,4,4,'#ff5c32','class="red"')
    for k in range(h//11):
        box(x+1,r(y+2,266),r(4,17),4,'#0d1027')
    if h>12:
        box(x+1,y+5,16,3,neon,f'class="wake" style="animation-delay:-{i%7*.5}s"')
    add('</g>')
for x in range(0,1200,114):
    box(x+24,213,4,68,'#111123')
    box(x+14,217,26,3,'#111123')
    add(f'<path d="M{x+26} 218q57 12 114 0" stroke="#14112a" fill="none" stroke-width="2"/>')
add('''<g transform="translate(0 235)"><g class="train">
<path d="M460 16l130 -14v31l-130 -11" fill="url(#beam)"/>
<rect width="440" height="34" fill="url(#car)"/>
<path d="M440 1h15l24 19v9h-39Z" fill="#ff7642"/>
<path d="M442 5h13l14 11h-27Z" fill="#15213a"/><path d="M468 21h10" stroke="#fff9cd" stroke-width="4"/>
</g></g>''')
box(0,268,1200,82,'#090b18')
box(0,269,1200,3,'#ff7443')
for i in range(52):
    box(28+22*i,276,18,3,'#565476' if weeks[i] else '#26233a')
add(f'''<rect x="22" y="13" width="265" height="158" rx="9" fill="#090b18" opacity=".83"/>
<g font-family="monospace" fill="#ffe8ce" font-weight="bold">
<text x="38" y="48" font-size="21" letter-spacing="3" fill="#ff9861">GITHUB ACTIVITY</text>
<text x="33" y="125" font-size="81" letter-spacing="-4">{sum(weeks):,}</text>
<text x="40" y="157" font-size="20">CONTRIBUTIONS</text>
<text x="1162" y="40" text-anchor="end" font-size="19" fill="#83e7ff">{sum(n>0 for n in counts)} ACTIVE DAYS</text>
<text x="30" y="322" font-size="21">{dates[0]:%d %b %Y}</text>
<text x="600" y="322" font-size="20" text-anchor="middle" fill="#ffac76">52 WEEKS  /  PEAK {max(weeks)} IN ONE WEEK</text>
<text x="1170" y="322" text-anchor="end" font-size="21">{dates[-1]:%d %b %Y}</text></g></svg>''')
Path('assets/skyline.svg').write_text('\n'.join(sky)+'\n')
