import urllib.request
import urllib.parse
import xml.etree.ElementTree as ET
from datetime import datetime, timezone, timedelta

KEYWORDS = ["춘천 수열에너지", "강원 수열클러스터", "한국수자원공사","급등","속보","데이터센터"]
KST = timezone(timedelta(hours=9))
now_str = datetime.now(KST).strftime("%Y-%m-%d %H:%M 기준")

html_parts = [f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>키워드 뉴스 모니터링</title>
<style>
  body {{ font-family: 'Malgun Gothic', sans-serif; max-width: 900px; margin: 30px auto; padding: 0 20px; background: #f8f9fa; color: #222; }}
  h1 {{ font-size: 22px; border-bottom: 2px solid #2c3e50; padding-bottom: 10px; }}
  .time {{ font-size: 13px; color: #666; float: right; font-weight: normal; }}
  .box {{ background: #fff; border: 1px solid #ddd; border-radius: 8px; padding: 16px 20px; margin-bottom: 20px; }}
  h2 {{ font-size: 17px; color: #1a73e8; margin-top: 0; }}
  ul {{ padding-left: 18px; margin: 0; }}
  li {{ margin-bottom: 10px; line-height: 1.5; }}
  a {{ text-decoration: none; color: #111; font-weight: 500; }}
  a:hover {{ text-decoration: underline; color: #1a73e8; }}
  .pub {{ font-size: 12px; color: #888; margin-left: 6px; }}
</style>
</head>
<body>
<h1>키워드 뉴스 모니터링 <span class="time">업데이트: {now_str}</span></h1>
"""]

for kw in KEYWORDS:
    encoded = urllib.parse.quote(kw)
    url = f"https://news.google.com/rss/search?q={encoded}&hl=ko&gl=KR&ceid=KR:ko"
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    with urllib.request.urlopen(req) as response:
        xml_data = response.read()
    root = ET.fromstring(xml_data)
    
    html_parts.append(f'<div class="box"><h2>#{kw}</h2><ul>')
    for item in root.findall('./channel/item')[:7]:
        title = item.find('title').text
        link = item.find('link').text
        pub_date = item.find('pubDate').text[:16] if item.find('pubDate') is not None else ""
        html_parts.append(f'<li><a href="{link}" target="_blank">{title}</a><span class="pub">({pub_date})</span></li>')
    html_parts.append('</ul></div>')

html_parts.append("</body></html>")

with open("index.html", "w", encoding="utf-8") as f:
    f.write("\n".join(html_parts))
