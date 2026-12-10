import urllib.request
import urllib.parse
import xml.etree.ElementTree as ET

KEYWORDS = ["춘천 수열에너지", "강원 수열클러스터", "한국수자원공사","속보","급등"]

def fetch_news(keyword):
    encoded = urllib.parse.quote(keyword)
    url = f"https://news.google.com/rss/search?q={encoded}&hl=ko&gl=KR&ceid=KR:ko"
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    with urllib.request.urlopen(req) as response:
        xml_data = response.read()
    root = ET.fromstring(xml_data)
    print(f"=== [{keyword}] 최신 뉴스 ===")
    for item in root.findall('./channel/item')[:3]:
        title = item.find('title').text
        link = item.find('link').text
        print(f"- {title}\n  {link}")

if __name__ == "__main__":
    for kw in KEYWORDS:
        fetch_news(kw)
