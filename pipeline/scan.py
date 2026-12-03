"""Daily trend scan from free RSS feeds; dedups against data/seen.json. Writes out/trends.json."""
import json, os, re, urllib.request, xml.etree.ElementTree as ET
FEEDS={'itsfoss':'https://news.itsfoss.com/rss/','phoronix':'https://www.phoronix.com/rss.php','xda':'https://www.xda-developers.com/feed/'}
seen=json.load(open('data/seen.json')) if os.path.exists('data/seen.json') else []
items=[]
for name,u in FEEDS.items():
    try:
        r=urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'techpulse-pipeline'}),timeout=20).read()
        for it in ET.fromstring(r).iter('item'):
            link=(it.findtext('link') or '').strip(); t=(it.findtext('title') or '').strip()
            if link and link not in seen: items.append({'source':name,'title':t,'link':link})
    except Exception as e: print('feed failed',name,e)
os.makedirs('out',exist_ok=True); json.dump(items[:30],open('out/trends.json','w'),ensure_ascii=False,indent=1)
print(len(items),'new items')
